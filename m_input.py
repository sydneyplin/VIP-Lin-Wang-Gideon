def m_input(input_struct, lat, long, width):
    input_struct['module']['cell_tech'] = 'AL_BSF'                 # Aluminum back surface field
    input_struct['module']['height'] = float(2.009)                    # height of the solar panel above the ground (m)
    input_struct['module']['tcoeff'] = float(0.0032)               # temp coefficent: how much electrical output changes for every 1C increase in temp above baseline
    input_struct['module']['stc_eff']['direct'] = float(18.2)        # solar cell efficiency under standard test conditions with direct sunlight
    input_struct['module']['stc_eff']['diffuse'] = float(18.2)       # solar cell efficiency under standard test conditions with diffused sunlight

    # Array struct fields
    input_struct['array']['config'] = 'tracking'                   # tracking vs fixed vs GSVBF positioning in terms of physical construction of the solar cells
    input_struct['array']['tilt'] = float(lat)                      # angle of the solar panel to maximize energy capture - often the latitude
    input_struct['array']['azimuth'] = float(90)                   # in degrees 90 = E/W facing, 180 = N/S facing
    input_struct['array']['albedo'] = float(0.3)                   # ratio of reflected to recieved solar radiation
    input_struct['array']['pitch'] = float(width)                     # spacing between rows (m)
    input_struct['array']['gsHeight'] = float(0.5)                 # for ground-sculpted systems
    input_struct['array']['elevation'] = float(3)                  # elevation (in m)

    # Sim struct fields
    input_struct['sim']['max_parallel_worker'] = float(0)          # 0 to execute on a single CPU core.
    input_struct['sim']['quickSim'] = True                         # Set false for 365-day simulation (slower)
    input_struct['sim']['save_simdat'] = True                      # Save detailed sim results including intermediate data
    input_struct['sim']['save_lightpattern'] = False               # Save the irradiance map on the ground between the rows

    # Scalar values
    input_struct['lat'] = lat
    input_struct['lon'] = long

    return input_struct

