# installer for the weewx-rtldavis driver
# Copyright 2019 Matthew Wall and Luc Heijst
# Distributed under the terms of the GNU Public License (GPLv3)

try:
    # weewx 5
    from weecfg.extension import ExtensionInstaller
except ImportError:
    # weewx 4
    from setup import ExtensionInstaller

def loader():
    return RtldavisInstaller()

class RtldavisInstaller(ExtensionInstaller):
    def __init__(self):
        super(RtldavisInstaller, self).__init__(
            version="1.0.0",
            name='rtldavis',
            description='Capture data from rtldavis',
            author="Luc Heijst",
            author_email="lheijst@gmail.com",
            files=[('bin/user',
                    ['bin/user/rtldavis.py'])
                   ]
        )
