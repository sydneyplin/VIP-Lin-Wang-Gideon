from pcse.input import YAMLCropDataProvider
from pcse.base import ParameterProvider
from pcse.input import WOFOST72SiteDataProvider
import pcse
from pcse.base import WeatherDataProvider, WeatherDataContainer
from pcse.util import reference_ET
import datetime as dt
import pandas as pd
from pcse.models import Wofost72_WLP_CWB, Wofost72_PP
#okay, fair warning ShadedWeatherDataProdvider was vibecoded by claude
#I know how everything works, but yeah Claude coded this because it would be an awful headache to read through WeatherDataProvider and WeatherDataContainer
#Also I do not know python subclasses well
#alright, enough excuses
#REMEMBER RADIATION SHOULD BE A LIST WITH UNITS AS THE FORM OF "J/m2/day"
class ShadedWeatherDataProvider(WeatherDataProvider):
    """Open-field weather, with IRRAD replaced by your own daily series."""

    def __init__(self, base, irrad_series, angstA=0.29, angstB=0.49): #what we(Claude) do, is we(Claude) extend on the WeatherDataProvider class. The first bunch of lines is loading in all of the data from the object we grafted onto
        #think of it like we made base, and then we transfer the values from base into our new object
        super().__init__()
        self.latitude = base.latitude
        self.longitude = base.longitude
        self.elevation = base.elevation
        self.description = [f"{type(base).__name__} with user-supplied IRRAD"]
        self.ETmodel = base.ETmodel
        self.angstA = getattr(base, "angstA", None) or angstA   #angstA and angstB a very necessary for calculating evaporation
        self.angstB = getattr(base, "angstB", None) or angstB   #These two lines just bring in the standard value, and if it doesn't exist we default to the template that was passsed in
        #So everything above is just copying data
        # irrad_series: pd.Series, index = dates, values = J/m2/day
        irrad = {pd.Timestamp(k).date(): float(v) for k, v in irrad_series.items()}
        #We need to pair each irradiation with it's day. This is necessary to do the next step.
        #the following comments after this are Claude comments
        for day in sorted(irrad):
            src = base(day)                      # open-field record for that day
            irr = irrad[day]                     # your value under the panels

            # E0/ES0/ET0 depend on radiation, so recompute them (returns mm/day)
            #Ok, this is Max again. E0, ES0, and ET0 are if you guessed already, values important to evaporation
            E0, ES0, ET0 = reference_ET(
                day, self.latitude, self.elevation,
                src.TMIN, src.TMAX, irr, src.VAP, src.WIND,
                self.angstA, self.angstB, ETMODEL=self.ETmodel)
            #Again. Max. The WeatherDataContainer is the object used to store each days data
            wdc = WeatherDataContainer(          # keyword arguments only
                LAT=self.latitude, LON=self.longitude,
                ELEV=self.elevation, DAY=day,
                IRRAD=irr,                       # the only value you replace
                TMIN=src.TMIN, TMAX=src.TMAX,
                TEMP= src.TEMP  or (src.TMIN + src.TMAX) / 2, #I changed this value so that it will take the original temp if it exists. This might also break the code too.
                VAP=src.VAP, WIND=src.WIND, RAIN=src.RAIN,
                E0=E0 / 10., ES0=ES0 / 10., ET0=ET0 / 10.)   # mm -> cm
            self._store_WeatherDataContainer(wdc, day)
    
def plant_growth(campdate,start,end, lat, lon, plant, plant_type, irrad): #ok so these are all of the variables I need
    #We set up the soil type using the dummy. Unless you want to get all nitty gritty and figure out what soil is at the place, this will be used
    crop_data = YAMLCropDataProvider()
    soil = pcse.input.DummySoilDataProvider()
    #crop_data.print_crops_varieties()
    #You said North Carolina and beets right?
    crop_data.set_active_crop(plant, plant_type)
    #I believe this sets moisture, original moisture
    sited = WOFOST72SiteDataProvider(WAV=10)
    #Bundle it all
    parameters=ParameterProvider(cropdata=crop_data,soildata=soil,sitedata=sited)
    #weather, uh I used Indiana Coordinates
    weatherdataprovider=pcse.input.NASAPowerWeatherDataProvider(lat, lon)
    weatherdataprovider=ShadedWeatherDataProvider(weatherdataprovider, irrad)
    #okay, so the first date is when the simulation starts, you know so rain and normal weather can happen for a bit
    agromanagement = [
        {
            campdate: {                       # campaign start date
                "CropCalendar": {
                    "crop_name": plant,            # must match the crop parameter set
                    "variety_name": plant_type,     # must match the variety exactly
                    "crop_start_date": start, 
                    "crop_start_type": "emergence",      # 'sowing' | 'emergence'
                    "crop_end_date": end,
                    "crop_end_type": "harvest",          # 'harvest' | 'maturity' | 'earliest'
                    "max_duration": 300,
                },
                "TimedEvents": None,
                "StateEvents": None,
            }
        }
    ]
    wofsim = Wofost72_WLP_CWB(parameters, weatherdataprovider, agromanagement)
    #Run that baby until it ends(maximum is hit) or crops get harvested
    wofsim.run_till_terminate()
    #I think this gives us day by day data
    df = pd.DataFrame(wofsim.get_output()).set_index("day")
    #Final day values for if I am correct storage parts of the plant like you know potatos
    # TAGP	Total above-ground production
    # TWSO	Storage organs (for sugar beet, the beet itself)
    # TWLV	Leaves
    # TWST	Stems
    # TWRT	Roots
    final_twso=df["TWSO"].iloc[-1]
    return final_twso #kg/ha that's the unit