def total_flights(df):
    return len(df)


def total_airlines(df):
    return df["op_unique_carrier"].nunique()


def total_airports(df):
    return df["origin"].nunique()


def avg_departure_delay(df):
    return round(df["dep_delay"].mean(), 2)


def avg_arrival_delay(df):
    return round(df["arr_delay"].mean(), 2)


def cancellation_rate(df):
    return round(df["cancelled"].mean() * 100, 2)