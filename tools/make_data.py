"""Generate the fictional Saltbush Coffee Roasters data (fixed seed)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(2207)
OUT = '/home/claude/b22/companion/data/'

# ---------- products ----------
prods = [
 # id, name, category, origin, roast, size_g, price_from_2023, price_from_2025-07
 ('P01','Saltbush House Blend','Blend','Brazil/Colombia','Medium',250,16.0,17.5),
 ('P02','Saltbush House Blend 1kg','Blend','Brazil/Colombia','Medium',1000,52.0,56.0),
 ('P03','Night Shift Espresso','Blend','Brazil/India','Dark',250,17.0,18.5),
 ('P04','Night Shift Espresso 1kg','Blend','Brazil/India','Dark',1000,55.0,59.0),
 ('P05','Morning Mallee Filter','Blend','Ethiopia/Kenya','Light',250,18.0,19.5),
 ('P06','Decaf Swiss Water','Blend','Colombia','Medium',250,18.0,19.5),
 ('P07','Ethiopia Yirgacheffe','Single Origin','Ethiopia','Light',250,22.0,24.0),
 ('P08','Colombia Huila','Single Origin','Colombia','Medium',250,20.0,22.0),
 ('P09','Guatemala Antigua','Single Origin','Guatemala','Medium',250,21.0,23.0),
 ('P10','Kenya AA','Single Origin','Kenya','Light',250,24.0,26.0),
 ('P11','Sumatra Mandheling','Single Origin','Indonesia','Dark',250,21.0,23.0),
 ('P12','PNG Highlands','Single Origin','Papua New Guinea','Medium',250,20.0,22.0),
 ('P13','Wholesale Espresso 5kg','Wholesale','Brazil/India','Dark',5000,235.0,255.0),
 ('P14','Wholesale House 5kg','Wholesale','Brazil/Colombia','Medium',5000,225.0,245.0),
 ('P15','Pour-Over Kit','Equipment',None,None,None,49.0,49.0),
 ('P16','Hand Grinder','Equipment',None,None,None,89.0,95.0),
 ('P17','Stovetop Moka Pot','Equipment',None,None,None,45.0,45.0),
 ('P18','Paper Filters x100','Equipment',None,None,None,9.0,9.5),
 ('P19','Keep Cup 12oz','Merchandise',None,None,None,32.0,32.0),
 ('P20','Saltbush Tote Bag','Merchandise',None,None,None,15.0,15.0),
]
products = pd.DataFrame(prods, columns=['product_id','product_name','category','origin','roast','bag_g','price_old','price_new'])
cost_ratio = {'Blend':0.38,'Single Origin':0.42,'Wholesale':0.52,'Equipment':0.55,'Merchandise':0.45}

# ---------- customers ----------
first = ['Olivia','Jack','Charlotte','Noah','Amelia','Oliver','Isla','William','Mia','Leo','Ava','Henry','Grace','Lucas','Chloe','Thomas','Zoe','James','Ella','Harrison','Sophie','Ethan','Ruby','Liam','Matilda','Archie','Priya','Wei','Aisha','Tom','Hannah','Sam','Mei','Daniel','Lily','Ben','Ivy','Raj','Nina','Max']
last = ['Nguyen','Smith','Wilson','Brown','Taylor','Martin','Anderson','Thompson','White','Chen','Kelly','Walker','Harris','Lee','Ryan','Singh','Patel','King','Wright','Scott','Murphy','Young','Hall','Allen','Mitchell','Clarke','Rossi','Papadopoulos','Kaur','Davies']
suburbs = [('Norwood','SA'),('Kent Town','SA'),('Prospect','SA'),('Glenelg','SA'),('Unley','SA'),('Port Adelaide','SA'),('Semaphore','SA'),('Burnside','SA'),('Magill','SA'),('Mawson Lakes','SA'),('Stirling','SA'),('Brighton','SA'),
           ('Fitzroy','VIC'),('Brunswick','VIC'),('Geelong','VIC'),('Newtown','NSW'),('Parramatta','NSW'),('Fremantle','WA'),('Subiaco','WA'),('Hobart','TAS'),('Darwin','NT'),('New Farm','QLD'),('Braddon','ACT')]
cafe_names = ['Little Wren Café','The Grind Room','Bluegum Kitchen','Corner Pocket Espresso','Salt & Ash','Harbour Lights Café','Morning Glory Eatery','Paper Plane Coffee','Two Magpies','Quandong Café',
              'The Long Table','Fig & Sparrow','Red Gum Bakery','Coast Road Kiosk','Old Mill Café','Night Owl Bar','Sunday Supply','Lantern Café','Banksia Brew','The Daily Loaf']
n_ret = 1300
start = pd.Timestamp('2023-07-01'); end = pd.Timestamp('2026-06-30')
cust = []
for i in range(n_ret):
    sub, st = suburbs[rng.choice(len(suburbs), p=np.r_[np.full(12,0.06),np.full(11,0.28/11)])]
    # signups grow over time
    if rng.random() < 0.18:   # existing customers from before the data starts
        d = pd.Timestamp('2021-03-01') + pd.Timedelta(days=int(rng.integers(0, 850)))
    else:
        d = start + pd.Timedelta(days=int((rng.beta(1.3,1.0))*((end-start).days-20)))
    cust.append((f'C{1001+i}', f'{rng.choice(first)} {rng.choice(last)}', sub, st, 'Retail', d))
for j,nm in enumerate(cafe_names):
    sub, st = suburbs[rng.integers(0,12)]
    d = start + pd.Timedelta(days=int(rng.integers(0,700)))
    cust.append((f'W{201+j}', nm, sub, st, 'Wholesale', d))
customers = pd.DataFrame(cust, columns=['customer_id','customer_name','suburb','state','segment','signup_date']).sort_values('signup_date', kind='stable').reset_index(drop=True)
isr = customers.segment=='Retail'
customers.loc[isr,'customer_id'] = [f'C{1001+i}' for i in range(isr.sum())]
customers.loc[~isr,'customer_id'] = [f'W{201+i}' for i in range((~isr).sum())]
# subscription flag for some retail customers
customers['subscriber'] = np.where((customers.segment=='Retail') & (rng.random(len(customers))<0.22), True, False)

# ---------- orders ----------
days = pd.date_range(start, end, freq='D')
def season(d):  # Adelaide winter bump (Jun-Aug), Dec gift bump
    m = d.month
    return 1 + 0.22*(m in (6,7,8)) + 0.12*(m in (5,9)) + 0.35*(m==12) - 0.10*(m in (1,2))
orders=[]; lines=[]; oid=100001
customers['_act'] = rng.gamma(0.7, 1.0, len(customers)) * np.where(customers.subscriber, 3.0, 1.0)
ret = customers[customers.segment=='Retail']; whs = customers[customers.segment=='Wholesale']
for d in days:
    t = (d-start).days/len(days)
    wd = d.dayofweek
    # cafe counter sales
    for store, base in (('Kent Town', 3.2), ('Port Adelaide', 1.9 if d >= pd.Timestamp('2024-03-01') else 0)):
        if base == 0: continue
        if store=='Kent Town' and d.dayofweek==6: base*=0.5
        lam = base*season(d)*(1+0.35*t)*(1.25 if wd>=5 else 1.0)
        for _ in range(rng.poisson(lam)):
            known = ret[ret.signup_date<=d]
            cid = None
            if rng.random() < 0.35:
                w = known._act.values / known._act.values.sum()
                cid = known.customer_id.iloc[rng.choice(len(known), p=w)]
            orders.append((oid, d, cid, 'Cafe', store)); oid+=1
    # online
    lam = 2.6*season(d)*(1+1.1*t)
    for _ in range(rng.poisson(lam)):
        known = ret[ret.signup_date<=d]
        if not len(known): continue
        w = known._act.values / known._act.values.sum()
        cid = known.customer_id.iloc[rng.choice(len(known), p=w)]
        orders.append((oid, d, cid, 'Online', None)); oid+=1
    # wholesale, weekdays
    if wd < 5:
        known = whs[whs.signup_date<=d]
        for _,r in known.iterrows():
            if rng.random() < 0.085*season(d):
                orders.append((oid, d, r.customer_id, 'Wholesale', None)); oid+=1
orders = pd.DataFrame(orders, columns=['order_id','order_date','customer_id','channel','store'])
# status
st = rng.random(len(orders))
orders['status'] = np.select([st<0.015, st<0.03], ['Refunded','Cancelled'], 'Complete')

pid = products.set_index('product_id')
retail_p = ['P01','P02','P03','P04','P05','P06','P07','P08','P09','P10','P11','P12','P15','P16','P17','P18','P19','P20']
retail_w = np.array([18,4,12,3,8,5,7,8,5,4,4,5,1.2,0.8,1.0,2.5,1.5,1.0]); retail_w=retail_w/retail_w.sum()
lid=1
for o in orders.itertuples():
    newprice = o.order_date >= pd.Timestamp('2025-07-01')
    if o.channel=='Wholesale':
        chosen = rng.choice(['P13','P14','P13','P14','P18'], size=rng.integers(1,3), replace=False)
        qtys = {p: (int(rng.integers(2,9)) if p!='P18' else int(rng.integers(2,6))) for p in chosen}
        disc = 0.10
    else:
        k = rng.choice([1,1,1,2,2,3])
        chosen = rng.choice(retail_p, size=k, replace=False, p=retail_w)
        qtys = {p: int(rng.choice([1,1,1,1,2,2,3])) for p in chosen}
        disc = 0.0
        if o.channel=='Online' and o.customer_id is not None and customers.set_index('customer_id').at[o.customer_id,'subscriber']: disc=0.10
        if o.order_date.month==11 and o.order_date.day>=24 and o.order_date.day<=30 and o.channel=='Online': disc=max(disc,0.20)  # Black Friday week
    for p,q in qtys.items():
        price = pid.at[p,'price_new'] if newprice else pid.at[p,'price_old']
        lines.append((lid, o.order_id, p, q, price, disc)); lid+=1
lines = pd.DataFrame(lines, columns=['line_id','order_id','product_id','quantity','unit_price','discount'])

# ---------- cost history (green bean costs rise) ----------
ch=[]
for p in products.itertuples():
    base = p.price_old*cost_ratio[p.category]
    ch.append((p.product_id, pd.Timestamp('2023-07-01'), round(base,2)))
    if p.category in ('Blend','Single Origin','Wholesale'):
        ch.append((p.product_id, pd.Timestamp('2024-10-01'), round(base*1.12,2)))
        ch.append((p.product_id, pd.Timestamp('2025-09-01'), round(base*1.27,2)))
    elif p.category=='Equipment':
        ch.append((p.product_id, pd.Timestamp('2025-03-01'), round(base*1.06,2)))
cost_history = pd.DataFrame(ch, columns=['product_id','effective_from','unit_cost'])

products_out = products.rename(columns={'price_new':'list_price'}).drop(columns='price_old')
products_out['bag_g'] = products_out['bag_g'].astype('Int64')

customers = customers.drop(columns='_act')
# write clean files
orders.to_csv(OUT+'orders.csv', index=False, date_format='%Y-%m-%d')
lines.to_csv(OUT+'order_lines.csv', index=False)
products_out.to_csv(OUT+'products.csv', index=False)
customers.to_csv(OUT+'customers.csv', index=False, date_format='%Y-%m-%d')
cost_history.to_csv(OUT+'cost_history.csv', index=False, date_format='%Y-%m-%d')

# ---------- messy export: June 2026 online orders as exported from the old shop platform ----------
o = orders[(orders.order_date>='2026-06-01')&(orders.channel!='Cafe')].merge(lines, on='order_id').merge(customers[['customer_id','customer_name','state']], on='customer_id', how='left').merge(products_out[['product_id','product_name']], on='product_id')
m = pd.DataFrame({
 'Order No': o.order_id.astype(str),
 'Order Date': o.order_date,
 'Customer': o.customer_name,
 'State': o.state,
 'Channel': o.channel,
 'Product': o.product_name,
 'Qty': o.quantity.astype(object),
 'Unit Price': o.unit_price,
 'Discount': o.discount,
})
n=len(m); r=rng.random
fmt_choice = rng.choice(['%Y-%m-%d','%d/%m/%Y','%d %b %Y'], size=n, p=[0.6,0.3,0.1])
m['Order Date'] = [d.strftime(f) for d,f in zip(m['Order Date'], fmt_choice)]
m['Customer'] = [ (c.upper() if r()<0.08 else ('  '+c if r()<0.08 else (c.lower()+' ' if r()<0.05 else c))) for c in m.Customer]
m['State'] = [ {'SA':'South Australia','VIC':'Vic','NSW':'nsw'}.get(s,s) if r()<0.15 else s for s in m.State]
m['Channel'] = [ (c.upper() if r()<0.1 else (c+' ' if r()<0.1 else c)) for c in m.Channel]
m['Unit Price'] = [ (f'${p:,.2f}' if r()<0.3 else f'{p:.2f}') for p in m['Unit Price']]
m['Discount'] = [ (f'{int(round(x*100))}%' if r()<0.4 else (f'{x}')) for x in m.Discount]
idx = rng.choice(n, 6, replace=False); m.loc[idx,'Qty'] = 'N/A'
idx2 = rng.choice(n, 3, replace=False); m.loc[idx2,'Qty'] = -1
m.loc[rng.choice(n,4,replace=False),'Customer'] = np.nan
dups = m.sample(7, random_state=5)
m = pd.concat([m, dups]).sort_values(['Order No']).reset_index(drop=True)
m.to_csv(OUT+'orders_export_raw.csv', index=False)
print(len(orders), len(lines), len(customers), len(m))
print(orders.channel.value_counts())
