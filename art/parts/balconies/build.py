"""Rebuild the complete kit and reader list together."""
import balcony
import fittings
import kit
import shops

balcony.build()
shops.build()
fittings.build()
kit.save()
