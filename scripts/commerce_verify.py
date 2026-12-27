"""Independent pandas rebuild from raw Olist files. No SQL views reused."""
import os,zipfile
from pathlib import Path
import pandas as pd,numpy as np
from xml.etree import ElementTree as ET
os.chdir(Path(__file__).resolve().parents[1])
def raw(k):return pd.read_csv('data/raw/olist_'+k+'_dataset.csv')
def b(k):return pd.read_csv('data/biz_'+k+'.csv')
def equal(a,b):np.testing.assert_allclose(a,b,rtol=1e-9,atol=.00001)
o=raw('orders').merge(raw('customers'),validate='1:1')
i=raw('order_items').merge(raw('products'),validate='m:1').merge(pd.read_csv('data/raw/product_category_name_translation.csv'),how='left',validate='m:1')
i['category']=i.product_category_name_english.fillna(i.product_category_name).fillna('Unclassified')
i['cents']=(i.price*100).round().astype(int)
assert len(i)==112650 and not i.duplicated(['order_id','order_item_id']).any()
o=o[o.order_status.eq('delivered')].copy()
o['day']=pd.to_datetime(o.order_purchase_timestamp).dt.normalize()
o['first']=o.groupby('customer_unique_id').day.transform('min')
o['yr']=o.day.dt.year;o['mo']=o.day.dt.month
o['late']=(pd.to_datetime(o.order_delivered_customer_date).dt.normalize()>pd.to_datetime(o.order_estimated_delivery_date)).where(o.order_delivered_customer_date.notna())
o=o.join(i.groupby('order_id').cents.sum(),on='order_id')
o['score']=o.order_id.map(raw('order_reviews').groupby('order_id').review_score.mean())
v=o[o.yr.isin([2017,2018])&o.mo.le(6)].copy()
assert len(v)==54206 and v.order_id.is_unique
for row in b('growth').itertuples():
 u=v[v.yr==row.yr]
 if pd.notna(row.mo):u=u[u.mo==row.mo]
 equal([len(u),u.cents.sum()/100,u.cents.mean()/100,u[u.day==u['first']].cents.sum()/100,u[u.day==u['first']].customer_unique_id.nunique()],[row.n,row.gmv,row.aov,row.initial,row.acquired])
for row in b('cohort').itertuples():
 d=o[o['first'].dt.year.eq(row.yr)&o['first'].dt.month.le(3)]
 if pd.notna(row.mo):d=d[d['first'].dt.month==row.mo]
 equal([d.customer_unique_id.nunique()]+[d[(d.day-d['first']).dt.days.between(1,n)].customer_unique_id.nunique() for n in (30,90)],[row.buyers,row.d30,row.d90])
l=i.merge(v[['order_id','yr']],on='order_id',validate='m:1')
for k in ['seller_id','category','product_id']:
 t=l.groupby([k,'yr']).cents.sum().unstack(fill_value=0)/100
 a=b(k).set_index(k).sort_index()
 assert t.index.equals(a.index)
 equal(t.to_numpy(),a[['g17','g18']].to_numpy())
 if k=='seller_id':continue
 s=l[l.yr==2018].groupby('order_id')[k].agg(['nunique','first'])
 m=v.join(s[s['nunique']==1]['first'].rename('group'),on='order_id').dropna(subset=['group','score'])
 r=m.groupby('group').score.agg(['size',lambda x:(x<=2).sum()])
 equal(a.loc[r.index,['rated','low']].to_numpy(),r.to_numpy())
 top=a.nlargest(10,'g18').index
 print(k,'other',len(m[~m.group.isin(top)]),sum(m[~m.group.isin(top)].score<=2))
 if k=='product_id':
  print('top3 punctual',m[m.group==a.nlargest(3,'g18').index[-1]].groupby('late').score.agg(['size',lambda x:(x<=2).sum()]))
for row in b('region').itertuples():
 d=v[v.customer_state==row.region];u=d[d.yr==2018]
 equal([d[d.yr==2017].cents.sum()/100,u.cents.sum()/100,len(u),u.late.sum(),u.late.count(),100*u.score.le(2).sum()/u.score.count()],[row.g17,row.g18,row.n18,row.misses,row.dated,row.low_pct])
assert len(b('region'))==27
print('Commercial checks passed')
