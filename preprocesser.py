import re
import pandas as pd

def preprocess(data):

    # Correct pattern for WhatsApp date format
    date_pattern = r'(\d{1,2}/\d{1,2}/\d{2}, \d{1,2}:\d{2}) - '

    # Split messages
    messages = re.split(date_pattern, data)[1:]

    # Pair date + message
    dates = messages[0::2]
    texts = messages[1::2]

    df = pd.DataFrame({'date': dates, 'raw_message': texts})

    # Convert date to datetime
    df['date'] = pd.to_datetime(df['date'], format='%d/%m/%y, %H:%M')

    # Separate user + message
    users = []
    msgs = []

    for m in df['raw_message']:
        # Split only once
        parts = m.split(': ', 1)

        if len(parts) == 2:
            users.append(parts[0])
            msgs.append(parts[1])
        else:
            # System / notification messages
            users.append("System")
            msgs.append(parts[0])

    df['user'] = users
    df['message'] = msgs

    df = df.drop(columns=['raw_message'])

    # Features
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name']=df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))
    df['period']=period
    return df
