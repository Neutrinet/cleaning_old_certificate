# /usr/bin/env python3
# -*- coding: utf-8 -*-
import argparse
import csv
import logging
import os
import sys
from datetime import datetime
from pprint import pprint

from jinja2 import Environment, FileSystemLoader

if __name__ == "__main__":
    current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))

    parser = argparse.ArgumentParser(
        "Neutrinet communication tool",
        description="Generate mails for Neutrinet's member",
    )
    parser.add_argument(
        "csv_file", help="Path to the CSV file containing members info."
    )
    parser.add_argument(
        "template_file", help="Path to the jinja2 mail template to use."
    )
    parser.add_argument(
        "--templates-dir",
        "-t",
        default="templates",
        help="Name of the templates directory",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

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
                        pass

            if not os.path.isfile(args.template_file):
                templates_dir = os.path.join(current_dir, args.templates_dir)
                template_filename_root, template_filename_ext = os.path.splitext(
                    args.template_file
                )
                if template_filename_ext != ".jinja2":
                    template = template_filename_root + ".jinja2"
                template = args.template_file
            else:
                templates_dir = os.path.dirname(args.template_file)
                template = os.path.basename(args.template_file)

            file_loader = FileSystemLoader(templates_dir)
            env = Environment(loader=file_loader, trim_blocks=True, lstrip_blocks=True)

            result = env.get_template(template)
            with open(
                os.path.join(current_dir, "output", user_info["email"] + ".txt"), "w"
            ) as ofd:
                ofd.write(result.render(user_info))
