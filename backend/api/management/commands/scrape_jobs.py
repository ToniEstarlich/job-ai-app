from django.core.management.base import BaseCommand
from api.models import Source, Job
import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser
import datetime

class Command(BaseCommand):
    help = "Scrape jobs from sources (example uses RSS/HTML) and save"

    def handle(self, *args, **options):
        sources = Source.objects.all()
        if not sources:
            # create demo sources: we use sample RSS feeds that allow scraping
            s = Source.objects.create(name="Python Jobs RSS", url="https://weworkremotely.com/categories/remote-programming-jobs.rss")
            sources = [s]
        for src in sources:
            try:
                print("Scraping", src)
                res = requests.get(src.url, timeout=15)
                if 'rss' in src.url or res.headers.get('content-type','').startswith('application/rss') or 'application/rss' in res.headers.get('content-type',''):
                    # parse RSS simply
                    soup = BeautifulSoup(res.text, 'xml')
                    items = soup.find_all('item')
                    for item in items[:30]:
                        title = item.find('title').text if item.find('title') else ''
                        link = item.find('link').text if item.find('link') else ''
                        desc = item.find('description').text if item.find('description') else ''
                        pub = item.find('pubDate').text if item.find('pubDate') else None
                        date_posted = None
                        if pub:
                            try:
                                date_posted = dateparser.parse(pub)
                            except:
                                date_posted = None
                        Job.objects.update_or_create(
                            url=link,
                            defaults={
                                'source': src,
                                'title': title,
                                'description': desc,
                                'date_posted': date_posted
                            }
                        )
                else:
                    # fallback: parse HTML for links - simplistic
                    soup = BeautifulSoup(res.text, 'html.parser')
                    for a in soup.select('a[href]')[:50]:
                        href = a['href']
                        if 'job' in href or 'remote' in (a.text or '').lower():
                            link = href if href.startswith('http') else src.url.rstrip('/') + '/' + href.lstrip('/')
                            title = a.get_text().strip() or 'Job'
                            Job.objects.update_or_create(
                                url=link,
                                defaults={'source': src, 'title': title, 'description': ''}
                            )
                src.last_scraped = datetime.datetime.utcnow()
                src.save()
            except Exception as e:
                print("Error scraping", src, e)
        print("Done scraping")
