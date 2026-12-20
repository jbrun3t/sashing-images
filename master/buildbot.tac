# The master: its state in the directory holding this file, its pipeline in /opt/sashing.
# The image's start command copies this file into the state volume, where buildbot
# upgrade-master reads `configfile` from it.

import os
import sys

from buildbot.master import BuildMaster
from twisted.application import service
from twisted.python.log import FileLogObserver, ILogObserver

basedir = os.path.abspath(os.path.dirname(__file__))
configfile = '/opt/sashing/master.cfg'

application = service.Application('buildmaster')
application.setComponent(ILogObserver, FileLogObserver(sys.stdout).emit)
BuildMaster(basedir, configfile, umask=None).setServiceParent(application)
