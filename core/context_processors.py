from twonumorg import get_environment


# noinspection unused-parameter
def global_environment(request) -> dict[str, str]:
    return {
        "environment": get_environment()
    }
