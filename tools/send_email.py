# /usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
import sys
from pprint import pprint

import requests
from jinja2 import Environment, FileSystemLoader

current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))


class SendEmail:
    env = ""
    template = ""
    infos_user = ""
    zammad_url = ""
    zammad_token = ""

    ticket = ""

    def __init__(self, config, template, infos_user, subject, tag=None):
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initialise")

        self.zammad_url = config["zammad"]["url"]
        self.zammad_token = config["zammad"]["token"]

        self.template = template
        self.infos_user = infos_user
        self.subject = subject
        self.tag = tag

        if not os.path.isfile(template):
            templates_dir = os.path.join(
                current_dir, config["template"]["template_dir"]
            )
            template_filename_root, template_filename_ext = os.path.splitext(template)
            if template_filename_ext != ".jinja2":
                template = template_filename_root + ".jinja2"
            self.template = template
        else:
            templates_dir = os.path.dirname(template)
            self.template = os.path.basename(template)

        file_loader = FileSystemLoader(templates_dir)
        self.env = Environment(loader=file_loader, trim_blocks=True, lstrip_blocks=True)

        self.logger.info("create ticket for " + self.infos_user["email"])

        self._send_email()
        if self.tag:
            self._add_tag()
        self._add_note()

    def _send_email(self):
        self.logger.debug(
            "create ticket for {email}".format(email=self.infos_user["email"])
        )

        if "firstname" in self.infos_user:
            fullname = self.infos_user["firstname"]
            if "lastname" in self.infos_user:
                fullname += " " + self.infos_user["lastname"]
        elif "lastname" in self.infos_user:
            fullname = self.infos_user["lastname"]
        else:
            fullname = self.infos_user.get("fullname")

        if fullname:
            recipient = '"{fullname}" <{email}>'.format(
                fullname=fullname, email=self.infos_user["email"]
            )
        else:
            recipient = self.infos_user["email"]

        if "uuid" in self.infos_user:
            note = "UUID {uuid}".format(uuid=self.infos_user["uuid"])
        else:
            note = ""

        data = {
            "title": self.subject,
            "group": "Renew VPN",
            "state_id": 4,
            "note": note,
            "customer_id": "guess:{email}".format(email=self.infos_user["email"]),
            "article": {
                "subject": "[Neutrinet] {subject}".format(subject=self.subject),
                "to": recipient,
                "body": self._generated_email(),
                "type": "email",
                "internal": False,
            },
        }
        self.ticket = requests.post(
            self.zammad_url + "/api/v1/tickets",
            json=data,
            headers={"Authorization": "Token token=" + self.zammad_token},
        )
        if self.ticket.status_code >= 400:
            raise RuntimeError(
                "Zammad error: {error}".format(error=self.ticket.json()["error"])
            )

        self.ticket_id = self.ticket.json()["id"]

    def _generated_email(self):
        self.logger.debug(
            "Generate email for {email}".format(email=self.infos_user["email"])
        )

        result = self.env.get_template(self.template)

        return result.render(self.infos_user)

    def _add_tag(self):
        self.logger.debug(
            "add tag in ticket {id} for {email}".format(
                id=self.ticket_id, email=self.infos_user["email"]
            )
        )

        requests.post(
            self.zammad_url + "/api/v1/tags/add",
            params={"object": "Ticket", "o_id": self.ticket_id, "item": self.tag},
            headers={"Authorization": "Token token=" + self.zammad_token},
        )

    def _add_note(self):
        self.logger.debug(
            "add note in ticket {id} for {email}".format(
                id=self.ticket_id, email=self.infos_user["email"]
            )
        )

        data = {
            "ticket_id": self.ticket_id,
            "title": "more user infos",
            "body": json.dumps(
                self.infos_user,
                sort_keys=True,
                default=str,
                indent=4,
                ensure_ascii=False,
            ),
            "type": "note",
            "internal": True,
        }

        response = requests.post(
            self.zammad_url + "/api/v1/ticket_articles",
            json=data,
            headers={"Authorization": "Token token=" + self.zammad_token},
        )
        if response.status_code >= 400:
            raise RuntimeError(
                "Zammad error: {error}".format(error=response.json()["error"])
            )
