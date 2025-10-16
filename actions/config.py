from dataclasses import dataclass


@dataclass
class OdooConfig:
    url: str = "https://ghlingenieros.com"
    db: str = "GHL"
    username: str = "development1@ghlingenieros.com"
    password: str = "3e7b42d407d53ea852b60ab32ccdd0260d0a9d27"