# /usr/bin/env python3
# -*- coding: utf-8 -*-
import configparser
import os
import sys
from datetime import datetime
from pprint import pprint

import psycopg2
import psycopg2.extras

if __name__ == "__main__":

    current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))
    config_file = os.path.join(current_dir, "conf/config.ini")

    config = configparser.ConfigParser()
    config.read(config_file)

    conn = psycopg2.connect("{dsn}".format(dsn=config["postgresql"]["dsn"]))
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute(
        'select count(id) as "ip_left" from address_pool where "ipVersion" = 4 and client_id = -1;'
    )

    print(cur.fetchone()[0])
