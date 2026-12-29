import csv,json,argparse
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--schedule',default='proyectos/output_pack/schedule.csv'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
 rows=list(csv.DictReader(open(a.schedule)))
 queue=[{'platform':r['platform'],'title':r['title'],'niche':r['niche'],'status':'dry-run-ready' if a.dry_run else 'pending_api_credentials','api':'YouTube Data API v3 / TikTok Content Posting API / Meta Graph API'} for r in rows]
 json.dump(queue,open('proyectos/output_pack/upload_queue.json','w'),indent=2)
 print('QUEUE_OK',len(queue))
if __name__=='__main__': main()
