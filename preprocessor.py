import re
import pandas as pd

# first ': ' in a message separates the sender from the text
SENDER_SEP = re.compile(r':\s')


def split_sender(message):
    """Same result as re.split('([\\w\\W]+?):\\s', message) -> (sender, text), but without the slow lazy-regex scan.
    Returns None for messages with no sender (group notifications)."""
    first = SENDER_SEP.search(message, 1)
    if first is None:
        return None
    rest = message[first.end():]
    # quirk kept from the original: when a second ': ' follows, the text part comes back empty
    return message[:first.start()], '' if SENDER_SEP.search(rest, 1) else rest


def preprocess(data):
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'

    messages = re.split(pattern, data)[1:]

    dates = re.findall(pattern, data)
    # Creating the two frames
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})

    # Convert message_date type
    df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %H:%M - ')

    df.rename(columns={'message_date': 'date'}, inplace=True)

    # Seperate the users_name and messages
    users = []
    messages = []
    for message in df['user_message']:
        entry = split_sender(message)
        if entry:  # user name
            users.append(entry[0])  # before colon(:) , the string is considered as user
            messages.append(entry[1])  # after colon , the string is considered as message(what the user as sent)
        else:
            users.append(
                'group_notification')  # if there is no colon(:), then the that msg is considered as grp notifications
            messages.append(message)  # and other msg are stored in msges

    # Creation of new columns with the respective names
    df['user'] = users
    df['message'] = messages
    df.drop(columns=['user_message'], inplace=True)

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    # finding the time period of the particular user
    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period

    return df

