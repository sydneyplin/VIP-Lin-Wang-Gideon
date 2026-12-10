#Name must be abbreviation
def price_finder_m(state,output,acres):
    hectares = acres * 0.404686
    with open("pricing.csv",'r') as f:
        lines=f.readlines()
        dict={}
        for i in lines[1:]:
            t=i.split(',')
            dict[t[0]]=float(t[1])
    return round(dict[state]*output*hectares,2)