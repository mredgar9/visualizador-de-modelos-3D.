"""Lambert: ambiente y difusa; una normal constante por cara."""
from .common import components, color

def shade(position, normal):
    return color(components(position, normal)[3])
