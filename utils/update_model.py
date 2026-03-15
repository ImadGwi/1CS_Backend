def update_model(instance, data: dict):
    for field, value in data.items():
        setattr(instance, field, value)
