def costs(usable_area):

    Capacity = usable_area * 233

    Module_cost = 272 * Capacity

    Balancing_cost = 359 * Capacity # structural and electrical

    Inverter_cost = 32 * Capacity

    Storage_cost = 397 * Capacity # energy storage system

    Mounting_cost = 475 * Capacity

    labor = 385 * Capacity

    Soft_Cost = 268 * Capacity #(Engineering, permits, connection, etc.)

    TCI = Module_cost + Balancing_cost + Inverter_cost + Storage_cost + Mounting_cost + labor + Soft_Cost #Total Installation cost

    #Operation Management (Annual costs)

    OMI = 20 * Capacity #Operation + Management + Insurance

    #Possible Decommissioning cost

    Decom = 80 * Capacity

    result = {
        "TCI": TCI,
        "OM": OMI,
        "DECOM": Decom
    }

    return result