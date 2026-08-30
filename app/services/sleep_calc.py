
def classify_sleep(hours_slept):
    if hours_slept < 5:
        return 'Poor'
    if hours_slept < 7:
        return 'Fair'
    if hours_slept <= 9:
        return 'Good'
    return 'Excellent'
