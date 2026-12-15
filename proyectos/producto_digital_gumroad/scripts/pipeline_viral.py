import argparse, json, csv, os, datetime
NICHOS = {
 'insurance': {'rpm': '$15-40', 'audience': 'US/UK', 'temas': ['Car insurance mistakes costing US drivers', 'Home insurance claim denied: 5 real reasons', 'Life insurance scams to avoid in 2025'], 'kw': 'car insurance US, home insurance claim, life insurance tips'},
 'legal': {'rpm': '$12-35', 'audience': 'US/UK', 'temas': ['7 contract clauses small businesses miss', 'Tenant rights basics every renter should know', 'Small claims court mistakes to avoid'], 'kw': 'legal tips US, contract mistakes, tenant rights'},
 'finance': {'rpm': '$15-45', 'audience': 'US/UK', 'temas': ['How US families cut monthly bills fast', 'Credit score basics explained simply', 'Debt payoff methods compared honestly'], 'kw': 'personal finance US, credit score, budgeting tips'},
 'saas': {'rpm': '$10-30', 'audience': 'US/UK', 'temas': ['I tested 5 invoicing tools for freelancers', 'AI tools that save 10 hours per week', 'Best project management for remote teams'], 'kw': 'SaaS reviews, AI tools, invoicing software'},
 'kuwait': {'rpm': '$12-38', 'audience': 'Kuwait/GCC expats', 'temas': ['Car insurance in Kuwait: expat guide', 'Health insurance for expats in Kuwait', 'Business setup basics in Kuwait'], 'kw': 'insurance Kuwait, expat Kuwait, health insurance Kuwait'},
}
def hooks(tema):
 return ['Stop! This mistake about ' + tema + ' is costing you money.', '3 mistakes in ' + tema + ' and how to fix number 2.', 'Nobody talks about this trick for ' + tema + '.']
def main():
 p = argparse.ArgumentParser(description='High RPM viral pipeline')
 p.add_argument('--nicho', default='insurance', choices=list(NICHOS.keys()))
 p.add_argument('--out', default='output_pack')
 args = p.parse_args()
 data = NICHOS[args.nicho]
 os.makedirs(args.out, exist_ok=True)
 rows = []
 for tema in data['temas']:
  for h in hooks(tema):
   rows.append({'fecha': str(datetime.date.today()), 'nicho': args.nicho, 'rpm': data['rpm'], 'audience': data['audience'], 'tema': tema, 'hook': h, 'keywords': data['kw']})
 csv_path = os.path.join(args.out, 'pipeline_' + args.nicho + '.csv')
 with open(csv_path, 'w', newline='', encoding='utf-8') as f:
  w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
  w.writeheader()
  w.writerows(rows)
 json_path = os.path.join(args.out, 'pipeline_' + args.nicho + '.json')
 with open(json_path, 'w', encoding='utf-8') as f:
  json.dump(rows, f, indent=2, ensure_ascii=False)
 print('OK nicho=' + args.nicho + ' rows=' + str(len(rows)))
 print(csv_path)
 print(json_path)
if __name__ == '__main__':
 main()
