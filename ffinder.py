#!/usr/bin/env python3

import bs4
import requests
import argparse
import validators
import re
import urllib
import random
import string
from datetime import datetime

#definitions for colored output
WHITE = "\033[37m"
BLUE = "\033[34m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BOLD=  "\033[1m"
UNDERLINED = "\033[4m"
END = "\033[0m"

logo = f"\
{WHITE + BOLD}              .........{END}\n\
{WHITE + BOLD}         ..... .;;...;c;,.... .{END}\n\
{WHITE + BOLD}       ...':l'.:oc;',llc:;ol,.  .{END}\n\
{WHITE + BOLD}    .. .,..ox;'........ .;cdd'.,. .{END}\n\
{WHITE + BOLD}   ..  .ok;'..,:. .''. ';'...:kc   ..{END}           {BOLD + UNDERLINED}v1.0{END}\n\
{WHITE + BOLD}  ..    'kKd..'cl,....;l:. ,xKd.    ..{END}\n\
{BLUE  + BOLD} ..   ...c0Xk'.,:.   .':' ;0Kk; .    ..{END}         {RED + BOLD}####### {END + GREEN}####### {END}\n\
{BLUE  + BOLD} . .'..  'x0k, ,:'';;',c' ;O0o.  ..,. .{END}         {RED + BOLD}#       {END + GREEN}#       # #    # #####  ###### ##### {END}\n\
{BLUE  + BOLD}.. .cddl;,;okdc:cclxOkkoccdkl,,:odd:. ..{END}        {RED + BOLD}#       {END + GREEN}#       # ##   # #    # #      #    # {END}\n\
{BLUE  + BOLD}..   'xKKOx;;x0l;::ldddcd0o':k0K0o.   ..{END}        {RED + BOLD}#####   {END + GREEN}#####   # # #  # #    # #####  #    # {END}\n\
{BLUE  + BOLD}..    'lO0Xx.:Oo,,,:llc:dk;'kK0kc.    ..{END}        {RED + BOLD}#       {END + GREEN}#       # #  # # #    # #      ##### {END}\n\
{BLUE  + BOLD} .   .. ;x00d,,lc'',;;;lc';xKOd'..    ..{END}        {RED + BOLD}#       {END + GREEN}#       # #   ## #    # #      #   # {END}\n\
{BLUE  + BOLD} ..   .. .:x0d:,.':lo:.',ckOx;. ..    .{END}         {RED + BOLD}#       {END + GREEN}#       # #    # #####  ###### #    # {END}\n\
{RED   + BOLD}  .    ..  .,lkd' cOb; ,xxc,.  .     .{END}\n\
{RED   + BOLD}   ...'  ..   .,,......;;'   .. ... .{END}           {BOLD}by ZaRyA-Program{END}\n\
{RED   + BOLD}    .',,..  .':ol',ll,.:l;  .  .,'..{END}\n\
{RED   + BOLD}      ..,....... .;ll;  .   ..,'..{END}\n\
{RED   + BOLD}        ...'.......... ...'''...{END}\n\
{RED   + BOLD}           . ..''.',,......{END}\n\
{RED   + BOLD}                 .......{END}\n\
"

Headers = {
        "User-Agent" : ""
}

Template = "METHOD;ACTION;DATA;COOKIES"
Separator = ' '

def validate_url(url):
    if not validators.url(url):
        raise SystemExit(f"[Error] Invalid URL: {url}")
    return urllib.parse.urlparse(url)

def validate_parser(parser):
    available_parsers = ["lxml", "html5lib", "html.parser"]
    if parser not in available_parsers:
        raise SystemExit(f"[Error] Invalid parser: {parser}")
    return parser

def validate_cookies(cookies):
    if re.fullmatch(r"^(?:\s*\w+\s*=\s*[^;]*;)+$", cookies):
        raise SystemExit(f"[Error] Invalid cookies format: {cookies}")
    return None if len(cookies) < 2 else dict(cookie.strip(' ').split('=') for cookie in cookies.split(';'))

def validate_autofill_random(mode):
    available_modes = ["str", "int"]
    if mode not in available_modes:
        raise SystemExit(f"[Error] Invalid option for '--autofill_random': {mode}")
    return mode

def validate_template(template):
    available_outs = ["CODE", "METHOD", "ACTION", "DATA", "COOKIES"]
    for out in template.split(';'):
        if out not in available_outs:
            raise SystemExit(f"[Error] Invalid template's format: {template}")
    return dict([out, ""] for out in template.split(';'))

def init_headers(args):
    if args.user_agent_list is None:
        Headers["User-Agent"] = args.user_agent
    elif not args.user_agent_random:
        index = args.user_agent_list[0]
        try:
            agent = args.user_agent_list[1][index]
            index = index + 1
        except:
            index = 0
            agent = args.user_agent_list[1][index]
        args.user_agent_list[0] = index
        Headers["User-Agent"] = agent.strip()
    else:
        agents = args.user_agent_list[1]
        Headers["User-Agent"] = random.choice(agents).strip()

def get_cookies(cookie_jar):
    cookie_dict = cookie_jar.get_dict()
    found = ['%s=%s' % (name, value) for (name, value) in cookie_dict.items()]
    return ';'.join(found)

def get_request(url, cookies, redirects_mode, timeout, verbose):
    if verbose:
        print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] trying to connect to URL: {url.geturl()}")
    try:
        response = requests.get(url.geturl(), headers=Headers, cookies=cookies, allow_redirects=redirects_mode, timeout=timeout, verify=args.disable_ssl_verification)
    except requests.ConnectionError as e:
        raise SystemExit("[Error] Connection Failure:", e)
    except requests.Timeout as e:
        raise SystemExit("[Error] Timeout:", e)
    except requests.RequestException as e:
        raise SystemExit("[Error] Request moudle Exception:", e)
    if verbose:
        print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] get the response from remote server: {response.status_code}")
    return response

def autofill_random_str(length):
    dictionary = string.ascii_letters + string.digits
    return ''.join(random.sample(dictionary, length))

def parse_for_forms(response, html, args):
    if args.verbose:
        print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] preparing the response for parsing")
    html = re.sub(r">\s+<", "><", html.replace('\n', ''))

    if args.verbose:
        print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] parsing the response")
    soup = bs4.BeautifulSoup(html, args.parser)

    forms = soup.find_all("form")
    
    for form in forms:
        try:
            method = form['method'].upper()
        except:
            method = "GET"
    
        try:
            action = form['action']
        except:
            continue
        data = {}
        
        if args.verbose:
            print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] form found: {method}")
    
        for child in form.descendants:
            try:
                varname = child['name']
            except:
                varname = None
            varname = None if varname == "" else varname
    
            if varname == None:
                continue
            
            if args.verbose:
                print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] varname found: {varname}")
    
            try:
                varvalue = child['value']
            except:
                varvalue = None
            varvalue = None if varvalue == "" else varvalue
    
            if varvalue == None:
                if args.autofill_random == "int":
                    varvalue = str(random.randint(0, args.autofill_max_number))
                elif args.autofill_random == "str":
                    varvalue = autofill_random_str(args.autofill_max_len)
                elif args.autofill_wordlist != None:
                    varvalue = random.choice(args.autofill_wordlist[1]).strip()

            data[varname] = urllib.parse.quote(varvalue) if varvalue != None else ""
            
            if args.verbose and data[varname] != "":
                print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{GREEN}INFO{END}] varvalue for {varname} found: {data[varname]}")
            elif args.verbose:
                print(f"[{BLUE + datetime.now().strftime('%H:%M:%S') + END}] [{YELLOW}WARNING{END}] varvalue for {varname} is empty")
    
        data = '&'.join(['%s=%s' % (name, value) for (name, value) in data.items()])

        # this is terrible, idk how to do this pretty
        if "CODE" in args.template:
            args.template["CODE"] = "{}".format(str(response.status_code) if args.html_code is None else "NULL-CODE")
        if "METHOD" in args.template:
            args.template["METHOD"] = method
        if "ACTION" in args.template:
            args.template["ACTION"] = "{}{}".format(action if args.url is None or ("https://" in action or "http://" in action) else args.url.scheme + "://" + args.url.netloc + action, '?' if method == "GET" else '')
        if "DATA" in args.template:
            args.template["DATA"] = "{}".format(data if data != "" else "NULL-DATA")
        if "COOKIES" in args.template:
            if not args.url is None:
                args.template["COOKIES"] = "{}".format(get_cookies(response.cookies) if get_cookies(response.cookies) != "" else "NULL-COOKIES")
            else:
                args.template["COOKIES"] = "NULL-COOKIES"

        res = args.template_sep.join(list(args.template.values()))
        
        print(res)
        if not args.output is None:
            args.output.write(res + '\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
            prog="ffinder",
            description="Finding all GET/POST forms on the WebSite",
            epilog="Developed by ZaRyA-Program",
            formatter_class=argparse.RawTextHelpFormatter)
    source_input = parser.add_mutually_exclusive_group(required=True)
    source_input.add_argument("-u", "--url", help="URL being checked", type=validate_url)
    source_input.add_argument("-uL", "--url-list", help="list of URLs being checked", type=argparse.FileType('r', encoding="latin-1"))
    source_input.add_argument("--html-code", help="html code being checked (without connecting)", type=str)
    parser.add_argument("-o", "--output", help="path to the output file", type=argparse.FileType('w'))
    parser.add_argument("-t", "--timeout", help="set timeout (default=10sec)", type=int, default=10)
    parser.add_argument("-q", "--quite", help="disable welcome message", action="store_true")
    parser.add_argument("-v", "--version", help="current version", action="version", version="%(prog)s v1.0")
    parser.add_argument("-sC", "--set-cookies", help="set cookies for request", type=validate_cookies, default="")
    parser.add_argument("-pr", "--prohibit-redirects", help="prohibit redirects", action="store_false")
    parser.add_argument("--verbose", help="verbose output", action="store_true")
    parser.add_argument("--disable-ssl-verification", help="disable SSL verification", action="store_false")
    parser.add_argument("--parser", help="set parser from available: lxml, html5lib, html.parse (default=lxml)", type=validate_parser, default="lxml")
    parser.add_argument("--user-agent", help="set user-agent", type=str, default="Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0")
    parser.add_argument("--user-agent-list", help="list of User Agents", type=argparse.FileType('r'))
    parser.add_argument("--user-agent-random", help="random mode for option '--user-agent-list'", action="store_true")
    parser.add_argument("--autofill-max-number", help="set max number for option '--autofill-random int' (default=4294967296)", type=int, default=4294967296)
    parser.add_argument("--autofill-max-len", help="set max length for option '--autofill-random str' (default=16)", type=int, default=16)
    parser.add_argument("-T", "--template", help="template of output:\
                        \nExample: \"OUT1;OUT2;...\"\
                        \nAvailable OUTs:\
                        \n  CODE - response code\
                        \n  METHOD - method of form\
                        \n  ACTION - action var of form\
                        \n  DATA - requested data of form\
                        \n  COOKIES - responsed cookies from website\
                        \nDefault template is: \"METHOD;ACTION;DATA;COOKIES\"\
                        \nDoesn't support duplicates of OUTs", type=validate_template, default=Template)
    parser.add_argument("-Ts", "--template-sep", help="separator for template (default=' ')", type=str, default=Separator)
    autofill = parser.add_mutually_exclusive_group()
    autofill.add_argument("--autofill-wordlist", help="autofill empty variables with random words from wordlist", type=argparse.FileType('r', encoding="latin-1"))
    autofill.add_argument("--autofill-random", help="autofill empty variables with random str/int (default=int)", type=validate_autofill_random)
    args = parser.parse_args()

    if not args.quite:
        print(logo)

    if not args.user_agent_list is None:
        args.user_agent_list = [0, args.user_agent_list.readlines()]
        if len(args.user_agent_list[1]) == 0:
            args.user_agent_list[1].append("")
    if not args.autofill_wordlist is None:
        args.autofill_wordlist = [0, args.autofill_wordlist.readlines()]
        if len(args.autofill_wordlist[1]) == 0:
            args.autofill_wordlist[1].append("")

    if args.verbose: 
        print(f"\n[*] starting @ {datetime.now().strftime("%H:%M:%S")} / {datetime.now().date()}\n")

    # Get the html code for next parse
    if not args.url is None:
        init_headers(args)
        response = get_request(args.url, args.set_cookies, args.prohibit_redirects, args.timeout, args.verbose)
        html = response.text
        parse_for_forms(response, html, args)
    
    elif not args.html_code is None:
        html = args.html_code
        parse_for_forms(None, html, args)
    elif not args.url_list is None:
        for line in args.url_list.readlines():
            args.url = validate_url(line.strip())
            init_headers(args)
            response = get_request(args.url, args.set_cookies, args.prohibit_redirects, args.timeout, args.verbose)
            html = response.text
            parse_for_forms(response, html, args)

    if args.verbose: 
        print(f"\n[*] ending @ {datetime.now().strftime('%H:%M:%S')} / {datetime.now().date()}")
