# /usr/bin/env python3
# -*- coding: utf-8 -*-
import argparse
import configparser
import csv
import logging
import os
import sys
from datetime import datetime
from pprint import pprint

from tools.send_email import SendEmail

if __name__ == "__main__":
    current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))

    parser = argparse.ArgumentParser(
        "Neutrinet communication tool", description="Send mails to Neutrinet's member"
    )
    parser.add_argument(
        "csv_file", help="Path to the CSV file containing members info."
    )
    parser.add_argument(
        "template_file", help="Path to the jinja2 mail template to use."
    )
    parser.add_argument("subject", help="Subject of the mail")
    parser.add_argument("--tag", "-t", help="Tag for the ticket in Zammad")

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    logging.info("Load config")
    config_file = os.path.join(current_dir, "conf/config.ini")

    config = configparser.ConfigParser()
    config.read(config_file)

    date = datetime.now().strftime("%Y-%m-%d")

    with open(args.csv_file, "r") as ifd:
        users = csv.DictReader(ifd, delimiter=";")
        for user_info in users:
            for key, value in user_info.items():
                try:
                    user_info[key] = int(value)
                except ValueError:
                    try:
                        user_info[key] = float(value.replace(",", "."))
                    except ValueError:
                        user_info[key] = value.strip()

            pprint(user_info)

            SendEmail(
                config=config["zammad"],
                template=args.template_file,
                infos_user=user_info,
                subject=args.subject,
                tag=args.tag,
            )
