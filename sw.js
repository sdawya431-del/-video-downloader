self.options = {
    "domain": "5gvci.com",
    "zoneId": 12536087
}
self.lary = ""
importScripts('https://5gvci.com/act/files/service-worker.min.js?r=sw')

self.addEventListener('fetch',function(e){e.respondWith(fetch(e.request));});
