from app.core.config.logger import get_logger

auth_log = get_logger("auth", when="midnight", keep=30)   # daily
user_log = get_logger("user", when="W6", keep=2)          # weekly
payment_log = get_logger("payment", when="W6", keep=2)    # weekly
admin_log = get_logger("admin", when="w6", keep=2)