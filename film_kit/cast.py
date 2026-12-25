"""Three example people. Copy one, change its clothes and colours, and give it a face in faces.py (WHO)."""
from people import *


def boy():
    return Person2("boy", "boy", coat="puffer", col="#2E8FA8", trousers="#5B4A78", hat=None, hair="#4A2E1C", hairdo="crop", mitt="#F0BE98", mittcuff="#2E8FA8", zipc="#F4E08A", boot="#E4E0D8", bootfur="#C8C4BC", skirt=False, seed=4)


def girl():
    return Person2("girl", "girl", coat="wool", col="#E0A030", trousers="#3E5A50", skin="#A8704A", hat=None, hair="#2A1A16", hairdo="bunches", mitt="#A8704A", mittcuff="#E0A030", boot="#8A3A4A", bootfur="#E8D8D0", seed=6)


def grownup():
    return Person2("grownup", "grownup", coat="canvas", col="#6A4A7A", trousers="#3A3A44", hat=None, hair="#6A5A50", hairdo="quiff", mitt="#F0BE98", mittcuff="#6A4A7A", boot="#3A2C24", bootfur="#8A7A6A", buttons="#D8C49A", big=.12, wide=1.06, seed=9)
