from pathlib import Path
import os,duckdb,pandas as pd,numpy as np
os.chdir(Path(__file__).resolve().parents[1])
Path("tableau/Data").mkdir(exist_ok=True, parents=True)
db=duckdb.connect()
for file in Path('data/raw').glob('*.csv'):
 key=file.stem.removeprefix('olist_').removesuffix('_dataset')
 if key!='geolocation': db.read_csv(str(file),sample_size=-1).create(key)
for name in ['orders','commerce']:db.execute(Path('scripts/'+name+'.sql').read_text())
def q(s):return db.sql(s).df()
def out(name,x):
 x.to_csv('data/biz_'+name+'.csv',index=False,float_format='%.8f')
 return x
def show(x):print(x.round(3).to_string(index=False))
x=out('growth',q("""select yr,mo,count(*) n,sum(gmv) gmv,avg(gmv) aov,count(distinct buyer) buyers,
count(distinct buyer) filter(first_date) acquired,sum(gmv) filter(first_date) initial,
sum(gmv) filter(not first_date) repeat_gmv,count(late) dated from commercial
group by grouping sets ((yr,mo),(yr)) order by yr,mo"""))
show(x)
for m in [1,3]:
 y=x[x.mo>=m].groupby('yr')[['n','gmv']].sum()
 a,b=y.n;g,h=y.gmv
 print(m,(h-g),100*(h/g-1),100*(b/a-1),100*((h/b)/(g/a)-1),(b-a)*(g/a+h/b)/2,(h/b-g/a)*(a+b)/2)
for col in ['category','seller_id','product_id']:
 y=q(f"""with amount_by_key as (select {col},sum(amount) filter(yr=2017) g17,sum(amount) filter(yr=2018) g18 from sales_lines group by 1)
 select *,row_number() over(order by g17 desc,{col}) r17,row_number() over(order by g18 desc,{col}) r18 from amount_by_key order by r18""")
 y[['g17','g18']]=y[['g17','g18']].fillna(0);y['gain']=y.g18-y.g17
 if col!='seller_id':
  k='sku' if col=='product_id' else col
  u=q(f"""select {k} as {col},count(*) orders,count(score) rated,sum(low_score) low,avg(score) stars,
  100*avg(low_score::int) low_pct,100*avg(late::int) late_pct,
  count(score) filter(not late) punctual_rated,100*avg(low_score::int) filter(not late) punctual_low
  from rated where yr=2018 and {k} is not null group by 1""")
  y=y.merge(u,how='left',validate='1:1')
 out(col,y);print(col)
 for n in ([5,10] if col=='category' else [10,50]):
  print(n,[(f,round(100*y.loc[y[f]<=n,v].sum()/y[v].sum(),3)) for f,v in [('r17','g17'),('r18','g18'),('r17','gain'),('r18','gain')]])
 print('active',sum(y.g17>0),sum(y.g18>0),'new',sum((y.g17==0)&(y.g18>0)),y[y.g17==0].gain.sum(), 'exit', y[y.g18==0].gain.sum())
 show(y.head(8 if col=='category' else 3))
 if col!='seller_id':
  for rk in [10,20,50]:
   print(rk,q(f"""select count(*) total,count(score) rated,sum(low_score) lows,100*avg(low_score::int) pct from rated where yr=2018 and {k} in (select {col} from y where r18<={rk})""").values)
  print('base',q(f"select count(*),count(score),sum(low_score) from rated where yr=2018 and {k} is not null").values)
reg=out('region',q("""select b.region,a.n n17,b.n n18,a.gmv g17,b.gmv g18,b.gmv-a.gmv gain,100*(b.gmv/a.gmv-1) growth,b.aov,b.dated,b.misses,b.late_pct,b.freight_pct,b.reviews,b.low_pct from regional a join regional b using(region) where a.yr=2017 and b.yr=2018 order by gain desc"""))
show(reg.head(7));show(out('cohort',q('from cohorts_q1 order by yr,mo')))
show(out('checks',q("""select yr,count(*) orders,count(distinct order_id) ids,sum(gmv) gmv,sum(items) item_count,count(score) rated,count(category) category_n,count(sku) sku_n from rated group by yr order by yr""")))
show(q("select yr,sum(amount),count(*) from sales_lines group by yr"))
import math
bridge=[]
for start in (1,3):
 period=x[x.mo>=start].groupby('yr')[['n','gmv','initial','repeat_gmv']].sum()
 a,b=period.n;g,h=period.gmv
 volume=(b-a)*(g/a+h/b)/2;ticket=(h/b-g/a)*(a+b)/2
 assert abs(volume+ticket-(h-g))<.005
 bridge.append([start,h-g,volume,ticket,period.initial.diff().iloc[1],period.repeat_gmv.diff().iloc[1]])
out('bridge',pd.DataFrame(bridge,columns=['first_month','change','volume','ticket','first_date','later_date']))
def load(n):return pd.read_csv('data/biz_'+n+'.csv')
ct,sl,sku=[load(n) for n in ['category','seller_id','product_id']]
focus=[]
for name,df in [('Categories',ct),('Sellers',sl),('Products',sku)]:
 for n in [5,10,50]:
  focus.append([name,n,*[100*df.loc[df[f]<=n,v].sum()/df[v].sum() for f,v in [('r17','g17'),('r18','g18'),('r17','gain'),('r18','gain')]]])
 for yr in ['17','18']:
  assert round(df['g'+yr].sum(),2)==round(x[(x.yr==int('20'+yr))&x.mo.isna()].gmv.item(),2)
out('focus',pd.DataFrame(focus,columns=['unit','top','share17','share18','prior_contribution','current_contribution']))
out('quarter',q("select region,quarter(bought) qtr,count(*) n,count(late) dated,sum(late) misses,100*avg(late::int) late_pct,sum(gmv) gmv from commercial where yr=2018 group by all order by region,qtr"))
co=load('cohort')
v=co[co.mo.isna()];rate=v.pct.values
se=100*math.sqrt(sum((v.pct/100)*(1-v.pct/100)/v.buyers))
adj=np.average(co[co.yr.eq(2018)&co.mo.notna()].pct,weights=co[co.yr.eq(2017)&co.mo.notna()].buyers)
print('interval',rate[1]-rate[0]-1.96*se,rate[1]-rate[0]+1.96*se,adj)
print('sales',bridge,'share',bridge[0][4]/bridge[0][1],reg.gain[:3].sum()/reg.gain.sum())
for r in x[x.mo.isna()].itertuples():
 assert q(f"select sum(amount),count(distinct (order_id,order_item_id)) from sales_lines where yr={r.yr}").iloc[0,0]==r.gmv
assert q("select count(*)=count(distinct order_id) from rated").iat[0,0]
def chart(name,labels,values):
 pd.DataFrame({'kpi':labels,'value':np.round(np.array(values,dtype=float),6)}).to_csv('tableau/Data/Olist_'+name+'.csv',index=False)
yy=['H1 2017','H1 2018']
chart('Order_volume',yy,x[x.mo.isna()].n)
chart('Order_value',yy,x[x.mo.isna()].aov)
chart('Leader_share',['Categories 17','Categories 18','Sellers 17','Sellers 18'],load('focus').query('top==10').iloc[:2][['share17','share18']].to_numpy().flatten())
chart('Category_scores',['Beauty','Watches','Home linen','Computers','Sports'],ct.low_pct[:5])
chart('State_growth',reg.region[:5],reg.gain[:5]/1000)
chart('State_delay',reg.region[:5],reg.late_pct[:5])
chart('First_buyers',yy,x[x.mo.isna()].acquired)
chart('Cohort_rates',['Q1 2017','Q1 2018'],rate)
