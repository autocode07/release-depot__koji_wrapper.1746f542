# -*- coding: utf-8 -*-

"""
Wraps a connection to koji, managing the session, and providing convenience
methods for interacting with the koji api.
"""
import os

import koji

from koji_wrapper.base import KojiWrapperBase


class KojiWrapper(KojiWrapperBase):

    def __init__(self, **kwargs):
        """TODO: Implement this function"""
        super(KojiWrapper, self).__init__(**kwargs)
        self.session = koji.ClientSession(self.koji_url)
        if self.kerberos:
            self.session.gssapi_login()
        elif self.username and self.password:
            self.session.login()

    def file_types(self, nvr, types=['image']):
        """
        :param nvr: nvr of the desired build
        :param types: list of koji archive types.  This is currently any of:
            'maven', 'win', or 'image'
        :returns: list of file types of given build
        """
        build_info = self.session.getBuild(nvr)
        if not build_info:
            return []
        
        archives = self.session.listArchives(buildID=build_info['id'])
        file_types = []
        
        for archive in archives:
            if archive.get('type_name') in types:
                file_types.append(archive.get('filename', ''))
        
        return file_types

    def srpm_url(self, nvr=None):
        """
        :param nvr: reference to the rpm of the desired package.
        This may be any of:

            - int ID
            - string N-V-R.A
            - string N-V-R.A@location
            - map containing 'name', 'version', 'release', and 'arch' (and
              optionally 'location')

        :returns: srpm url for a given nvr
        """
        if nvr is None:
            return None
            
        rpm_info = self.session.getRPM(nvr)
        if not rpm_info:
            return None
            
        build_info = self.session.getBuild(rpm_info['build_id'])
        if not build_info:
            return None
            
        return self._build_srpm_url(rpm=rpm_info, build=build_info)

    def _build_srpm_url(self, rpm=None, build=None):
        """TODO: Implement this function"""
        if not rpm or not build:
            return None
            
        # Construct the SRPM URL based on koji's standard path structure
        package_name = build['package_name']
        version = build['version']
        release = build['release']
        
        # Find the source RPM
        srpms = self.session.listRPMs(buildID=build['id'], arches='src')
        if not srpms:
            return None
            
        srpm = srpms[0]
        srpm_filename = srpm['name'] + '-' + srpm['version'] + '-' + srpm['release'] + '.src.rpm'
        
        # Build the URL path
        path_info = koji.PathInfo(topdir=self.koji_topdir)
        srpm_path = path_info.build(build) + '/src/' + srpm_filename
        
        return self.koji_url.rstrip('/') + '/packages' + srpm_path
