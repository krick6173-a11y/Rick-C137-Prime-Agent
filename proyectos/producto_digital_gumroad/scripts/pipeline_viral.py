#!/usr/bin/env python3
import argparse, json, os
NICHES = {
 'insurance': {'rpm': '25-45 USD', 'audience': 'US UK', 'keywords': ['life insurance quotes','health insurance cost','travel insurance comparison','pet insurance worth it','insurance checklist'], 'titles': ['Life Insurance in Your 30s: What US Buyers Search First','Health Insurance Cost in the US: Real Ranges Explained','Travel Insurance Comparison for UK Holidaymakers','Pet Insurance Worth It? Honest Cost Breakdown','7 Insurance Mistakes That Cost You Money']},
 'legal': {'rpm': '20-40 USD', 'audience': 'US UK', 'keywords': ['freelance contract template','visa sponsorship basics','tenant rights guide','small business legal basics','legal checklist'], 'titles': ['Freelance Contract Essentials for UK Creators','Visa Sponsorship Basics: Documents You Need','Tenant Rights Checklist Before You Sign','Small Business Legal Basics in Plain English','When to Hire a Lawyer: Clear Signals']},
 'finance': {'rpm': '20-38 USD', 'audience': 'US UK', 'keywords': ['budgeting apps','credit cards beginners','emergency fund guide','investing basics','finance fees comparison'], 'titles': ['Budgeting Apps Compared for Beginners','Credit Cards for Beginners: Fees Explained','Emergency Fund: How Much Is Enough','Investing Basics Without the Hype','5 Finance Fees That Quietly Drain You']},
 'saas': {'rpm': '30-60 USD', 'audience': 'US UK B2B', 'keywords': ['best crm freelancers','saas alternatives','crm pricing comparison','workflow automation tools','saas review'], 'titles': ['Best CRM for Freelancers in 2026','Top Alternatives to Popular SaaS Tools','CRM Pricing Comparison: What You Really Pay','Workflow Automation Tools That Save Hours','Honest SaaS Review: Pros, Cons and Who It Fits']},
 'kuwait': {'rpm': '15-35 USD', 'audience': 'Kuwait expats', 'keywords': ['jobs in kuwait english','cost of living kuwait','housing areas kuwait','bank account kuwait expat','schools in kuwait'], 'titles': ['Jobs in Kuwait for English Speakers','Cost of Living in Kuwait: Realistic Breakdown','Best Housing Areas for Expats in Kuwait','Opening a Bank Account in Kuwait as an Expat','Schools in Kuwait: What Parents Ask First']}
}
def build(niche):
 info = NICHES[niche]
 lines = []
 lines.append('# Viral Content Pack - ' + niche)
 lines.append('Audience: ' + info['audience'])
 lines.append('Estimated RPM range: ' + info['rpm'])
 lines.append('')
 lines.append('## Keywords')
 for k in info['keywords']:
  lines.append('- ' + k)
 lines.append('')
 lines.append('## Titles')
 for t in info['titles']:
  lines.append('- ' + t)
 lines.append('')
 lines.append('## Outline')
 lines.append('1. Quick answer for busy readers')
 lines.append('2. Real costs and requirements')
 lines.append('3. Comparison table')
 lines.append('4. Common mistakes to avoid')
 lines.append('5. Checklist before you start')
 lines.append('6. FAQ')
 lines.append('7. Disclaimer and affiliate disclosure')
 lines.append('')
 lines.append('## Next step')
 lines.append('Publish one long piece, derive 3 short pieces, measure CTR and conversions, then duplicate the winner.')
 return chr(10).join(lines) + chr(10)
def main():
 p = argparse.ArgumentParser()
 p.add_argument('--nicho', required=True)
 p.add_argument('--out', required=True)
 args = p.parse_args()
 if args.nicho not in NICHES:
  raise SystemExit('nicho invalido: ' + args.nicho + ' validos: ' + ', '.join(sorted(NICHES.keys())))
 os.makedirs(args.out, exist_ok=True)
 content = build(args.nicho)
 open(os.path.join(args.out, 'content_pack.md'), 'w', encoding='utf-8').write(content)
 open(os.path.join(args.out, 'titles.txt'), 'w', encoding='utf-8').write(chr(10).join(NICHES[args.nicho]['titles']) + chr(10))
 meta = {'niche': args.nicho, 'rpm_estimado': NICHES[args.nicho]['rpm'], 'audience': NICHES[args.nicho]['audience'], 'keywords': NICHES[args.nicho]['keywords']}
 open(os.path.join(args.out, 'metadata.json'), 'w', encoding='utf-8').write(json.dumps(meta, indent=2))
 print('OK ' + args.nicho + ' -> ' + args.out)
if __name__ == '__main__':
 main()
