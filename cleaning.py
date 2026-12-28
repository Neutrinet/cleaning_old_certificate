# /usr/bin/env python3
# -*- coding: utf-8 -*-
import configparser
import logging
import os
import sys
from datetime import datetime

from tools.get_users_expire import GetUsersExpire
from tools.liberate_ip import LiberateIp
from tools.send_email import SendEmail

if __name__ == "__main__":
    current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))

    logging.basicConfig(
        filename=os.path.join(
            current_dir, "logs/clean-" + datetime.now().strftime("%Y-%m-%d") + ".log"
        ),
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    logging.info("Load config")

    config_file = os.path.join(current_dir, "conf/config.ini")

    config = configparser.ConfigParser()
    config.read(config_file)

    date = datetime.now().strftime("%Y-%m-%d")
    get_users = GetUsersExpire(config, date)

    users_ago_2_months = get_users.find_user_interval(interval="- '2 months'")
    users_today = get_users.find_user_interval(interval="+ '0 day'")
    users_in_15_days = get_users.find_user_interval(interval="+ '15 days'")
    users_in_2_months = get_users.find_user_interval(interval="+ '2 months'")

    subject = "Renouvellement de votre certificat de connexion au VPN - VPN certificate renewal"
    tag = "certificate renewal"

    for user_ago_2_months in users_ago_2_months:
        SendEmail(
            config=config["zammad"],
            template="expire-ago-2-months",
            infos_user=user_ago_2_months,
            subject=subject,
            tag=tag,
        )

    for user_today in users_today:
        SendEmail(
            config=config["zammad"],
            template="expire-today",
            infos_user=user_today,
            subject=subject,
            tag=tag,
        )

    for user_in_15_days in users_in_15_days:
        SendEmail(
            config=config["zammad"],
            template="expire-in-15-days",
            infos_user=user_in_15_days,
            subject=subject,
            tag=tag,
        )

    for user_in_2_months in users_in_2_months:
        SendEmail(
            config=config["zammad"],
            template="expire-in-2-months",
            infos_user=user_in_2_months,
            subject=subject,
            tag=tag,
        )

    LiberateIp(
        config=config, date=date, from_interval="25 years", to_interval="3 months"
    )
