# Caldera plugin: SSL

This plugin adds HTTPS to Caldera.

## Overview

When this plugin has been loaded, Caldera will start the HAProxy service on the machine and then serve Caldera at `https://[YOUR_IP]:8443`, in addition to the normal `http://[YOUR_IP]:8888`.

To enable the plugin, install HAProxy, stop Caldera, add `ssl` to the `plugins` list in `conf/local.yml` (`conf/default.yml` before the first start and with `--insecure`), and start Caldera again.

All deployed agents should use the correct address to connect to Caldera. 

To change the proxy details, copy `templates/haproxy.conf` to `conf/haproxy.conf` in the folder of the plugin, modify the copy and restart Caldera. The plugin then reads the copy. Both files expect Caldera at `127.0.0.1:8888`; set that line in the copy to the host and port of your Caldera server.

[Read the full docs](https://caldera.readthedocs.io/en/latest/Plugin-library.html#ssl)

## Requirements
* Any Linux or MacOS
* HaProxy >= 1.8

> install haproxy using `brew install haproxy` (MacOS) or `sudo apt-get install haproxy` (Linux)


**Warning:** This plugin uses a default self-signed ssl certificate and key which is insecure. It is highly recommended that you generate your own before using the plugin to increase the safety of the system. Find documentation to do so in the full Caldera docs here: http://caldera.readthedocs.io

If using a self-signed certificate, you may have to update your system preferences to trust the certificate. Additionally, when downloading agents with `curl`, you may have to use the `--insecure` flag to ignore the SSL certificate check for the Caldera server.
