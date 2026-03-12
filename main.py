import datetime
import time

def log(s, typ="log"):
   print(str(datetime.datetime.now()) + " [" + typ + "] " + s) 
   
log("starting up")
started = time.time()

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from minify_html import minify

with open("translate.html", "r") as file:
    translate = file.read()

with open("rubik.woff2", "rb") as file:
    rubik = file.read()

langs = requests.get("https://translate.google.com/m?sl=auto&mui=sl").text
soup = BeautifulSoup(langs, "html.parser")
l = -1 # its -1 and not 0 so I can exclude the Detect language one
builtup = ""
builtup2 = ""
for element in soup.find_all(class_=["language-item"]):
    l = l + 1
    name = element.get_text()
    href = element.find("a").get("href")
    code = parse_qs(urlparse(href).query).get("sl")[0]
    builtup = builtup + '<option value="'+ code +'">' + name + '</option>'
    if code != "auto":
        builtup2 = builtup2 + '<option a=1 value="'+ code +'">' + name + '</option>'
    
log("there is " + str(l) + " languages!")
translate = translate.replace("<!-- FROM -->", builtup)
translate = translate.replace("<!-- TO -->", builtup2)

translate = minify(translate, minify_css=True)
class handler(BaseHTTPRequestHandler):
    def log_message(*args):
        return
    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        post_data = self.rfile.read(content_length).decode("utf-8")
        
        if len(parse_qs(post_data)) < 3:
            self.send_response(422)
            self.end_headers()
            return
        if not parse_qs(post_data).get("sl") or not parse_qs(post_data).get("tl") or not parse_qs(post_data).get("q"):
            self.send_response(422)
            self.end_headers()
            return
        
        replacef = parse_qs(post_data).get("sl")[0]
        replacet = parse_qs(post_data).get("tl")[0]
        
        translator = requests.get("https://translate.google.com/m?" + post_data).text
        soup2 = BeautifulSoup(translator, "html.parser")
        
        self.send_response(200)
        self.end_headers()
        translate2 = translate.replace("a=1 value=" + replacet + ">", "a=1 value=" + replacet + " selected>")
        translate2 = translate2.replace("<option value=" + replacef + ">", "<option value=" + replacef + " selected>")
        translate2 = translate2.replace("<textarea autofocus id=search name=q required>", "<textarea id=search name=q required>" + parse_qs(post_data).get("q")[0])
        self.wfile.write(translate2.replace("Translation", soup2.find(class_="result-container").text).encode("utf-8"))
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(translate.encode("utf-8"))
            return
        elif self.path == "/rubik.woff2":
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Cache-Control", "public, max-age=2592000") 
            self.end_headers()
            self.wfile.write(rubik)
            return
        else:
            self.send_response(404)
            self.end_headers()
            return
            
            
log("ready in " + str(round(time.time() - started, 2)) + "s")
log("listening on http://localhost:9828")
ThreadingHTTPServer(("127.0.0.1", 9828), handler).serve_forever()