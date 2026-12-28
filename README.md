# Caldera plugin: SSL

This plugin adds HTTPS to Caldera.

## Overview

When this plugin has been loaded, Caldera will start the HAProxy service on the machine and then serve Caldera at `https://[YOUR_IP]:8443`, in addition to the normal `http://[YOUR_IP]:8888`.

The plugin is not enabled by default. To enable it, install HAProxy (see below), stop Caldera, add `ssl` to the `plugins` list in `conf/local.yml` (`conf/default.yml` if you start the server with `--insecure`), and start Caldera again.

All deployed agents should use the correct address to connect to Caldera. 

If you would like to modify any of the proxy details, you can do so by copying the `templates/haproxy.conf` file to `conf/haproxy.conf`, modifying the copy and restarting Caldera. When that copy exists, the plugin reads only the copy. Both files are in the folder of the plugin. They expect Caldera at `127.0.0.1:8888`; if you change the host or port of Caldera, change that line in the copy too.

## Requirements
* Any Linux or MacOS
* HaProxy >= 1.8

> install haproxy using `brew install haproxy` (MacOS) or `sudo apt-get install haproxy` (Linux)


**Warning:** This plugin uses a default self-signed ssl certificate and key which is insecure. It is highly recommended that you generate your own before using the plugin to increase the safety of the system. Find documentation to do so in the full Caldera docs here: http://caldera.readthedocs.io

If using a self-signed certificate, you may have to update your system preferences to trust the certificate. Additionally, when downloading agents with `curl`, you may have to use the `--insecure` flag to ignore the SSL certificate check for the Caldera server.
