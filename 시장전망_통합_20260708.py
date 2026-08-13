#!/usr/bin/env python
# coding: utf-8

# [STEP1 - 시장전망 변수전처리]
# - 필요한 변수들을 DB에서 검색, 엑셀파일로 저장
# - 결과파일 : 지역단위변수_전처리완료, 지역단위변수_월별실거래가, 이벤트날짜

# In[1]:


import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import matplotlib.font_manager as fm
font_name = fm.FontProperties(fname="C:/Windows/Fonts/malgun.ttf").get_name()
plt.rc("font", family=font_name)
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')
import math
import glob, os
from datetime import datetime, timedelta


# In[2]:


files = glob.glob('data/*m2당가*.csv')
file = files[np.argmax([os.path.getmtime(f) for f in files])]


# In[3]:


rdb = pd.read_csv(file,dtype={'JK_CODE':str})


# In[4]:


rdb['JK_NM1'].unique()


# In[5]:


amax = rdb.TD.max()
# rdb.drop(rdb.loc[rdb.TD==amax].index,axis=0,inplace=True) # 분기 넘어선 달을 제거


# In[6]:


rdb.rename({'JK_NM1':'도시','JK_NM2':'구시군'},axis=1,inplace=True)
rdb.구시군.fillna('',inplace=True)


# In[7]:


rdb.도시.fillna(method='ffill',inplace=True)
rdb.구시군.fillna('',inplace=True)


# In[8]:


rdb.head()


# In[9]:


rdb['시점'] = rdb.TD.astype(str).str[:4] + '/' + rdb.TD.astype(str).str[-2:]


# In[10]:


jk = pd.read_csv('data/지역기본_260709.csv')


# In[11]:


jk['도시'].unique()


# In[12]:


jk.구시군.fillna('',inplace=True)


# In[13]:


files = glob.glob('data/*인구추계*.csv')
file = files[np.argmax([os.path.getmtime(f) for f in files])]

pop = pd.read_csv(file)
pop['도시'].unique()


# In[14]:


pop['도시'] = pop['도시'].replace({
    '강원도': '강원특별자치도',
    '제주특별자치도': '제주도'
})

pop['인구추계'] = pop['인구추계'].replace({'-': np.nan}).astype(float)
pop = pop.groupby(['시점', '도시'], as_index=False)['인구추계'].sum()

if '전국' not in pop['도시'].unique():
    pop_total = pop.groupby('시점', as_index=False)['인구추계'].sum()
    pop_total['도시'] = '전국'
    pop = pd.concat([pop, pop_total], axis=0, ignore_index=True)

pop


# In[15]:


pop['월'] = '01'


# In[16]:


month = pd.DataFrame(['01','02','03','04','05','06','07','08','09','10','11','12'],columns=['월'])


# In[17]:


pop


# In[18]:


dt = pd.concat([pd.DataFrame(pop.시점.unique().repeat(12),columns=['연']), pd.concat([month]*pop.시점.nunique(),axis=0,ignore_index=True)],axis=1)


# In[19]:


city = jk.copy()


# In[20]:


a = pd.concat([city]*len(dt),axis=0,ignore_index=True)
a.sort_values(['도시','구시군'],ignore_index=True,inplace=True)
b = pd.concat([dt]*len(city),axis=0,ignore_index=True)
b['시점'] = b.연.astype(str)+'/'+b.월

frame = pd.concat([a, b],axis=1)


# In[21]:


pop['시점'] = pop.시점.astype(str)+'/'+pop.월


# In[22]:


pop['인구추계'] = pop.인구추계.replace({'-':np.nan}).astype(float)


# In[23]:


pop.sort_values(by=['도시','시점'],inplace=True)


# In[24]:


pop.head()


# In[25]:


pop.loc[pop.도시=='세종특별자치시'].set_index('시점').인구추계.plot()


# In[26]:


frame.도시.unique()


# In[27]:


pop.도시.unique()
# pop.도시.replace({'세종특별자치시':'세종특별시','제주특별자치도':'제주도'},inplace=True)


# In[28]:


local_x = frame[['도시','구시군','시점']].merge(pop[['도시','시점','인구추계']],'left',on=['도시','시점'])


# In[29]:


pop.loc[pop.도시=='세종특별자치시'].set_index('시점').인구추계.plot()


# In[30]:


local_x = local_x.merge(rdb.drop(['TD'],axis=1),'left',on=['도시','구시군','시점'])


# In[31]:


files = glob.glob('data/*분양물량*.csv')
file = files[np.argmax([os.path.getmtime(f) for f in files])]

bun = pd.read_csv(file)


# In[32]:


bun['도시'].unique()


# In[33]:


bun['시점'] = bun.시점.astype(str).str[:4] + '/' + bun.시점.astype(str).str[4:6]


# In[34]:


bun_city = bun.groupby(['도시','시점']).분양물량.sum().reset_index()


# In[35]:


bun.head()


# In[36]:


bun = pd.concat([bun,bun_city],axis=0,ignore_index=True)


# In[37]:


bun.tail()


# In[38]:


bun.구시군.fillna('',inplace=True)


# In[39]:


bun.도시.unique()


# In[40]:


len(bun)


# In[41]:


local_x = local_x.merge(bun,'left',on=['도시','구시군','시점'])


# In[42]:


local_x.head()


# In[43]:


local_x.sort_values(by=['도시','구시군','시점'],inplace=True)


# In[44]:


local_x


# In[45]:


# local_x['인구추계_interpolate'] = local_x.groupby(['도시','구시군'])['인구추계'].apply(lambda x: x.interpolate())
local_x['인구추계_interpolate'] = local_x.groupby(['도시','구시군']).인구추계.apply(lambda x: x.interpolate()).reset_index(drop=True)


# In[46]:


local_x


# In[47]:


local_x.loc[(local_x.도시=='서울특별시')&(local_x.구시군=='')].set_index('시점').인구추계_interpolate.plot()#.tail()


# In[48]:


timeindex = pd.date_range(start=min(local_x.시점),periods=len(local_x.시점.unique()),freq='M')
timedict = dict(zip(sorted(local_x.시점.unique()), sorted(timeindex)))
local_x.시점.replace(timedict,inplace=True)
local_x.rename({'시점':'ds'},axis=1,inplace=True)


# In[49]:


rng = pd.date_range(start=rdb.시점.max(),periods=13,freq='M')
maxdate = str(rng[-1])[:10]


# In[50]:


local_x = local_x.loc[local_x.ds<=maxdate]


# In[51]:


local_x


# In[52]:


local_x.drop(['JK_CODE','인구추계'],axis=1,inplace=True)


# In[53]:


local_x.분양물량.fillna(0,inplace=True)


# In[54]:


ind_date = str(datetime.today())[:10].replace('-','')


# In[55]:


local_x.to_excel('data/지역단위변수_전처리완료_{}.xlsx'.format(ind_date),index=False)


# In[56]:


files = glob.glob('data/*_평당가.csv')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
file


# In[57]:


print(len(pd.read_csv('data/20260712_월별실거래_평당가.csv')))


# In[58]:


real = pd.read_csv(file,dtype={'JK_CODE':str})


# In[59]:


print(len(real['JK_NM1']))
real['JK_NM1'].value_counts()


# In[60]:


real.rename({'JK_NM1':'도시','JK_NM2':'구시군'},axis=1,inplace=True)


# In[61]:


real.도시.fillna(method='ffill',inplace=True)
real.구시군.fillna('',inplace=True)


# In[62]:


real['시점'] = real.TD.astype(str).str[:4]+'/'+real.TD.astype(str).str[-2:]


# In[63]:


timeindex = pd.date_range(start=min(real.시점),periods=len(real.시점.unique()),freq='M')
timedict = dict(zip(sorted(real.시점.unique()), sorted(timeindex)))
real['ds'] = real.시점.copy()
real.ds.replace(timedict,inplace=True)


# In[64]:


real
# 체크할 것 : ds 컬럼 제대로 들어갔는지, last date 직전월 맞는지


# In[65]:


real.loc[(real.도시=='경기도')&(real.구시군=='성남시')].set_index('ds').평당가.plot()


# In[66]:


real[['도시','구시군','ds','평당가']].to_excel('data/지역단위변수_월별실거래가_{}.xlsx'.format(ind_date),index=False)


# In[67]:


files = glob.glob('data/전국단위변수_전처리완료_*.xlsx')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
file


# In[68]:


global_x = pd.read_excel(file)


# In[69]:


event = global_x.set_index('ds').기준금리.diff().reset_index()
event.loc[event.기준금리<0,'event'] = 'down'
event.loc[event.기준금리==0,'event'] = 'freeze'
event.loc[event.기준금리>0,'event'] = 'up'


# In[70]:


event.set_index('ds').기준금리.rolling(3).mean().dropna().plot()


# In[71]:


timeindex = pd.date_range(start=str(event.ds.max()+timedelta(days=1))[:7],periods=12,freq='M')
event_s = pd.DataFrame(timeindex, columns=['ds'])
event_s['기준금리'] = 0
event_s['event'] = 'freeze'
event = pd.concat([event, event_s],axis=0)


# In[72]:


timeindex = pd.date_range(start=str(event.ds.max()+timedelta(days=1))[:7],periods=1,freq='M')
event_s = pd.DataFrame(timeindex, columns=['ds'])
event_s['기준금리'] = 0
event_s['event'] = 'freeze'
event = pd.concat([event, event_s],axis=0)


# In[73]:


timeindex = pd.date_range(start=str(event.ds.max()+timedelta(days=1))[:7],periods=2,freq='M')
event_s = pd.DataFrame(timeindex, columns=['ds'])
event_s['기준금리'] = 0
event_s['event'] = 'freeze'
event = pd.concat([event, event_s],axis=0)


# In[74]:


event


# In[75]:


plt.plot(event.set_index('ds').기준금리)


# In[76]:


r_init = global_x.기준금리.dropna().values[0]
d_init = global_x.loc[global_x.기준금리.dropna().index[0],'ds']
event['기준금리_scenario'] = np.nan
event.loc[event.ds>=d_init,'기준금리_scenario'] = event.loc[event.ds>=d_init,'기준금리'].cumsum() + r_init


# In[77]:


event.set_index('ds').기준금리.rolling(6).mean().dropna().plot()


# In[78]:


event.to_excel('data/이벤트날짜_{}.xlsx'.format(ind_date),index=False)


# [STEP2 - neuralprophet]
# - 전국단위변수, 지역단위변수에 대한 향후 1년간의 예측값 생성
# - 결과파일 : g_pred, l_pred

# In[79]:


import numpy as np
import pandas as pd
import matplotlib.pylab as plt
import matplotlib as mpl
import matplotlib.font_manager as fm
font_name = fm.FontProperties(fname="C:/Windows/Fonts/malgun.ttf").get_name()
plt.rc("font", family=font_name)
mpl.rcParams["axes.unicode_minus"] = False
from tqdm import tqdm
import time
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import glob,os
from tensorflow.keras.models import load_model
from tensorflow.keras import optimizers
import tensorflow.keras
import keras
import tensorflow as tf
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
from neuralprophet import NeuralProphet,set_random_seed
set_random_seed(27)
import datetime
ind_date = str(datetime.date.today()).replace('-','') # 산출날짜


# In[80]:


files = glob.glob('data/*전국단위변수*.xlsx')
file1 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_전처리완료*.xlsx')
file2 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_월별실거래가*.xlsx')
file3 = files[np.argmax([os.path.getmtime(f) for f in files])]

print(file1)
print(file2)
print(file3)


# In[81]:


### 전처리 완료한 데이터셋 input
global_x = pd.read_excel(file1)
local_x = pd.read_excel(file2)
local_y = pd.read_excel(file3)


# In[82]:


local_y.rename({'평당가':'월별실거래가'},axis=1,inplace=True)


# In[83]:


### 실거래가 데이터 지수화
local_y['지역'] = local_y.도시+'_'+local_y.구시군
local_y.loc[local_y.지역.isnull(),'지역'] = local_y.도시

local_y.sort_values(['지역','ds'],inplace=True)
local_y.reset_index(drop=True,inplace=True)

local_y['월별실거래가'] = local_y.groupby('지역').월별실거래가.fillna(method='ffill')
local_y['월별실거래가roll'] = list(local_y.groupby(['지역']).월별실거래가.rolling(3).mean())

tmp = local_y[['지역','ds','월별실거래가roll']].dropna().groupby('지역')[['ds']].min().reset_index()
tmp2 = tmp.merge(local_y[['지역','ds','월별실거래가roll']],'left',on=['지역','ds'])
tmp2.rename({'월별실거래가roll':'월별실거래가0'},axis=1,inplace=True)

tmp3 = local_y.merge(tmp2,'left',on=['지역','ds'])
tmp3['월별실거래가0'] = tmp3.groupby(['지역']).월별실거래가0.fillna(method='ffill')
tmp3['월별실거래가지수'] = tmp3.월별실거래가roll / tmp3.월별실거래가0

local_y = local_y.merge(tmp3[['지역','ds','월별실거래가지수']], 'left', on = ['지역','ds'])


# In[84]:


### 데이터 사용 기간 설정 (추산된 데이터 제한용)
y = datetime.date.today().year
m = datetime.date.today().month

### 예측 기간 설정
pred_end = str(datetime.datetime(y+1,m,1) - datetime.timedelta(days=1))[:10]

futureindex = pd.date_range(start = min(global_x.ds), end = pred_end, freq='M')


# In[85]:


### event 데이터 input (기준금리의 등락으로 생성한 event 데이터)
files = glob.glob('data/*이벤트날짜*.xlsx')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
print(file)

event_df = pd.read_excel(file)

event_df.기준금리.fillna(0,inplace=True)
event_df.event.fillna('freeze',inplace=True)


# In[86]:


norm_g_x = global_x.reset_index(drop=True)


# In[ ]:


### 전국단위변수 예측
norm_g_x = global_x.reset_index(drop=True)
fore_cols1 = global_x.columns

hist_metrics = pd.DataFrame(columns=['n','var_name','corrcoef','MAE','RMSE','Loss','RegLoss','epochs'])

new_df = pd.DataFrame()
hist = []
n = 10
for i in range(1, n+1):

    tmp = pd.DataFrame()
    start = time.time()
    
    data = norm_g_x[fore_cols1].sort_values('ds')

    for c in fore_cols1[1:]:
        st = str(min(data.loc[data[c].notnull(),'ds']))[:10]
        en = str(max(data.loc[data[c].notnull(),'ds']))[:10]

        df = data.loc[(data.ds >= st) & (data.ds <= en),['ds',c]]

        df['y'] = df[c].diff()

        n_future = len(futureindex[futureindex > en])
        n_lag = 6

        model = NeuralProphet(n_forecasts = n_future,
                                n_lags = n_lag,
                                loss_func = 'MSE',
                                yearly_seasonality = 5,
                                weekly_seasonality = 12,
                                daily_seasonality = False)
        model = model.add_events(['up','down','freeze'], regularization = 0)

        df = model.create_df_with_events(df, event_df.loc[(event_df.ds >= st) & (event_df.ds <= pred_end), ['ds','event']]) # 예측기간 설정

        metrics = model.fit(df.drop(c,axis=1), freq='M')
        y_future = model.make_future_dataframe(df.drop(c,axis=1), periods=n_future, n_historic_predictions=True)

        y_forecasts = model.predict(y_future)

        y_forecasts[c] = y_forecasts['yhat{}'.format(n_future)]
        y_forecasts[c] = y_forecasts[c].cumsum()
        
        k = n_future + n_lag
        
        y_forecasts[c] = y_forecasts[c] + df.iloc[k-1, 1]

        df_ = y_forecasts[['ds','y',c]]

        a = np.ma.masked_invalid(df_.loc[ : (len(df_)-n_future-1), c].dropna())
        b = np.ma.masked_invalid(df.loc[k-1 :, c])
        cor = np.ma.corrcoef(a,b)[0,1]
        
        hist_tmp = [i, c, cor]
        hist_tmp.extend(metrics.iloc[-1].to_list())
        hist.append(hist_tmp)
        
        print(c, cor)
        
        df_['n'] = i

        if c==fore_cols1[1]:
            tmp = df_[['n','ds',c]]
        else:
            tmp = tmp.merge(df_[['n','ds',c]], 'outer', on=['n','ds'])
    
    new_df = pd.concat([new_df, tmp], axis=0, ignore_index=True)
    print(i,'/',n)
    print(f'{time.time()-start:.4f}','sec')
print('done!')

### 소요시간 40m


# In[ ]:


g_pred = new_df.sort_values('ds')


# In[ ]:


hist_metrics = pd.DataFrame(hist,columns=['n','var_name','corrcoef','MAE','RMSE','Loss','RegLoss','epochs'])
hist_metrics['local_name'] = '전국'


# In[ ]:


hist_metrics.loc[hist_metrics.Loss>0.1]


# In[ ]:


### Loss > 0.1인 값 제거
hist_metrics.drop(hist_metrics.loc[(hist_metrics.n==3)&(hist_metrics.var_name=='M2')].index,axis=0,inplace=True)

hist_metrics2 = hist_metrics.drop(columns = 'local_name').pivot_table(index='var_name',values=hist_metrics.drop(columns = 'local_name').columns[2:]).reset_index()

hist_metrics2.to_excel('result/metrics/g_hist_{}.xlsx'.format(ind_date))


# In[ ]:


### 전국단위변수 예측치 output
g_pred = g_pred.sort_values('ds').pivot_table(index='ds',values=fore_cols1[1:]).reset_index()
g_pred.to_csv('data/g_pred_{}.csv'.format(ind_date),index=False)


# In[87]:


g_pred = pd.read_csv('data/g_pred_20260713.csv')


# In[88]:


local_x.rename({'인구추계_interpolate':'인구추계'},axis=1,inplace=True)

### 지역단위변수 예측
local_x['지역'] = local_x.도시+'_'+local_x.구시군
local_x.loc[local_x.지역.isnull(),'지역'] = local_x.도시

norm_l_x = local_x[['ds','지역','인구추계','m2당가','분양물량']]
norm_l_x['분양물량'] = norm_l_x.분양물량.fillna(0)

locals_ = norm_l_x.지역.unique()
#fore_cols2 = norm_l_x.columns
fore_cols2 = ['ds','지역','m2당가']


# In[89]:


norm_l_x.to_excel('잠깐보고지움.xlsx')


# In[90]:


import torch

print(torch.__version__)
print(torch.cuda.is_available())
print(torch.cuda.get_device_name(0))


# In[91]:


hist_metrics = pd.DataFrame(columns=['n','local_name','var_name','corrcoef','MAE','RMSE','Loss','RegLoss','epochs'])
new_df = pd.DataFrame()
for l in locals_:
    print(l)
    new_df_tmp = pd.DataFrame()
    hist = []
    # n = 10
    n = 1
    for i in range(1,n+1):

        tmp = pd.DataFrame()
        start = time.time()

        data = norm_l_x.loc[norm_l_x.지역==l,fore_cols2].sort_values('ds')

        for c in fore_cols2[2:3]:
            try:
                st = str(min(data.loc[data[c].notnull(),'ds']))[:10]
                en = str(max(data.loc[data[c].notnull(),'ds']))[:10]
            except:
                st = '2000-01-01'
                en = pred_end
            finally:

                df = data.loc[(data.ds>=st)&(data.ds<=en),['ds',c]]

                df[c] = df[c].rolling(3).mean()
                df['y'] = df[c].diff()

                n_future = len(futureindex[futureindex>en])
                n_lag = 6

                model = NeuralProphet(n_forecasts = n_future,
                                        n_lags = n_lag,
                                        loss_func = 'MSE',
                                        yearly_seasonality = 5,
                                        weekly_seasonality = 12,
                                        daily_seasonality = False)
                
                model = model.add_events(['up','down','freeze'], regularization=0)
                
                try:
                    df = model.create_df_with_events(df, event_df.loc[(event_df.ds>=st)&(event_df.ds<=pred_end),['ds','event']])

                    metrics = model.fit(df.drop(c,axis=1),freq='M')
                    y_future = model.make_future_dataframe(df.drop(c,axis=1),periods=n_future,n_historic_predictions=True)
                    y_forecasts = model.predict(y_future)

                    y_forecasts[c] = y_forecasts['yhat{}'.format(n_future)]
                    y_forecasts[c] = y_forecasts[c].cumsum()

                    k = n_future + n_lag

                    y_forecasts[c] = y_forecasts[c] + df.iloc[k-1,1]
                    
                    df_ = y_forecasts[['ds','y',c]]

                    a = np.ma.masked_invalid(df_.loc[:len(df_)-n_future-1, c].dropna())
                    b = np.ma.masked_invalid(df.loc[k-1:, c])
                    cor = np.ma.corrcoef(a,b)[0,1]

                    hist_tmp = [i, l, c, cor]
                    hist_tmp.extend(metrics.iloc[-1].to_list())
                    hist.append(hist_tmp)

                    print(c, cor)

                except:
                    print(c, 'pass')
                    df[c] = 0
                    df_ = df[['ds','y',c]]

                finally:
                    df_['n'] = i
                    df_['지역'] = l
                    
                    if c==fore_cols2[2]:
                        tmp = df_[['ds','n','지역',c]]
                    else:
                        tmp = tmp.merge(df_[['ds','n','지역',c]],'outer',on=['n','ds','지역'])

        new_df_tmp = pd.concat([new_df_tmp,tmp],axis=0,ignore_index=True)
        print(i,'/',n)
    new_df = pd.concat([new_df, new_df_tmp], axis=0, ignore_index=True)
    hist_metrics = pd.concat([hist_metrics,pd.DataFrame(hist, columns=['n','local_name','var_name','corrcoef','MAE','RMSE','Loss','RegLoss','epochs'])])
    print(f'{time.time()-start:.4f}','sec')
print('done!')

### 소요시간: 196m 40.9s


# In[92]:


l_pred_ = new_df.sort_values(['ds','지역'])


# In[93]:


hist_metrics.loc[hist_metrics.Loss > 0.1]


# In[94]:


hist_metrics.loc[hist_metrics.Loss > 0.1].local_name.value_counts()


# In[95]:


l_pred_.to_csv('data/l_pre_{}_tmp.csv'.format(ind_date),index=False)


# In[96]:


dellist = hist_metrics.loc[hist_metrics.Loss > 0.1,['n','local_name','var_name']]#.local_name.unique()


# In[97]:


### Loss > 0.1인 값 제거
for i in np.array(dellist):
    i0 = i[0]
    i1 = i[1]
    i2 = i[2]
    l_pred_.loc[(l_pred_.n==i0)&(l_pred_.지역==i1),i2] = np.nan


# In[98]:


l_pred_.loc[(l_pred_.지역=='충청남도_예산군')&l_pred_.m2당가.isnull()]


# In[99]:


hist_metrics.reset_index(drop=True,inplace=True)


# In[100]:


### Loss > 0.1인 값 제거
#hist_metrics.loc[hist_metrics.Loss>0.1]
for i in np.array(dellist):
    i0 = i[0]
    i1 = i[1]
    i2 = i[2]
    hist_metrics.loc[(hist_metrics.n==i0)&(hist_metrics.local_name==i1)&(hist_metrics.var_name==i2),hist_metrics.columns[3:]] = np.nan


# In[101]:


hist_metrics2 = hist_metrics.pivot_table(index=['local_name','var_name'], values=hist_metrics.columns[3:],dropna=False).reset_index()


# In[102]:


hist_metrics2.to_excel('result/metrics/l_hist_{}.xlsx'.format(ind_date),index=False)


# In[103]:


l_pred = l_pred_.pivot_table(index=['ds','지역'],values=fore_cols2[2:],dropna=False).reset_index()


# In[104]:


l_pred.to_csv('data/l_pred_{}.csv'.format(ind_date),index=False)


# In[105]:


l_pred = pd.read_csv('data/l_pred_20260714.csv')


# [STEP3 - MLP회귀]
# - MLP회귀를 사용해 지역별 월별실거래가 예측
# - 결과파일 : 지역별 .h5 모델 파일

# In[106]:


import numpy as np
import pandas as pd
import matplotlib.pylab as plt
import matplotlib as mpl
import matplotlib.font_manager as fm
import itertools
font_name = fm.FontProperties(fname="C:/Windows/Fonts/malgun.ttf").get_name()
plt.rc("font", family=font_name)
mpl.rcParams["axes.unicode_minus"] = False
from tqdm import tqdm
import time, glob, os, datetime
import warnings
warnings.filterwarnings(action='ignore')
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense
from tensorflow.keras import optimizers
import tensorflow.keras
import tensorflow as tf
from sklearn.preprocessing import OneHotEncoder, LabelEncoder, StandardScaler, MinMaxScaler,RobustScaler,MaxAbsScaler, Normalizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from keras.callbacks import Callback, EarlyStopping, LambdaCallback
import glob
import datetime
ind_date = str(datetime.date.today()).replace('-','')


# In[107]:


files = glob.glob('data/*전국단위변수*.xlsx')
file1 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_전처리완료*.xlsx')
file2 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_월별실거래가*.xlsx')
file3 = files[np.argmax([os.path.getmtime(f) for f in files])]

print(file1)
print(file2)
print(file3)

### 전처리 완료한 데이터셋 input
global_x = pd.read_excel(file1)
local_x = pd.read_excel(file2)
local_y = pd.read_excel(file3)  


# In[108]:


local_x.rename({'인구추계_interpolate':'인구추계'},axis=1,inplace=True)

local_x['지역'] = local_x.도시+'_'+local_x.구시군
local_x.loc[local_x.지역.isnull(),'지역'] = local_x.도시

local_y.rename({'평당가':'월별실거래가'},axis=1,inplace=True)


# In[109]:


### 실거래가 데이터 지수화
local_y['지역'] = local_y.도시+'_'+local_y.구시군
local_y.loc[local_y.지역.isnull(),'지역'] = local_y.도시

local_y.sort_values(['지역','ds'],inplace=True)
local_y.reset_index(drop=True,inplace=True)

local_y['월별실거래가'] = local_y.groupby('지역').월별실거래가.fillna(method='ffill')
local_y['월별실거래가roll'] = list(local_y.groupby(['지역']).월별실거래가.rolling(3).mean())

tmp = local_y[['지역','ds','월별실거래가roll']].dropna().groupby('지역')[['ds']].min().reset_index()
tmp2 = tmp.merge(local_y[['지역','ds','월별실거래가roll']],'left',on=['지역','ds'])
tmp2.rename({'월별실거래가roll':'월별실거래가0'},axis=1,inplace=True)

tmp3 = local_y.merge(tmp2,'left',on=['지역','ds'])
tmp3['월별실거래가0'] = tmp3.groupby(['지역']).월별실거래가0.fillna(method='ffill')
tmp3['월별실거래가지수'] = tmp3.월별실거래가roll / tmp3.월별실거래가0

local_y = local_y.merge(tmp3[['지역','ds','월별실거래가지수']], 'left', on = ['지역','ds'])


# In[110]:


### event 데이터 input (기준금리의 등락으로 생성한 event 데이터)
files = glob.glob('data/*이벤트날짜*.xlsx')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
print(file)

event_df = pd.read_excel(file)

event_df.기준금리.fillna(0,inplace=True)
event_df.event.fillna('freeze',inplace=True)


# In[111]:


### 데이터 사용 기간 설정 (추산된 데이터 제한용)
y = datetime.date.today().year
m = datetime.date.today().month
data_end = '2026-06-30' # 수동설정

### 예측 기간 설정
pred_end = '2027-06-30' # 수동설정

futureindex = pd.date_range(start = min(global_x.ds), end = pred_end, freq='M')


# In[112]:


g_pred = pd.read_csv('data/g_pred_20260713.csv')
l_pred = pd.read_csv('data/l_pred_20260714.csv')


# In[113]:


g_pred['ds'] = pd.to_datetime(g_pred.ds)
l_pred['ds'] = pd.to_datetime(l_pred.ds)


# In[114]:


### 전국단위변수 예측
norm_g_x = global_x.reset_index(drop=True)

### 지역단위변수 예측
norm_l_x = local_x[['ds','지역','인구추계','m2당가','분양물량']]
norm_l_x.분양물량.fillna(0,inplace=True)

locals_ = norm_l_x.지역.unique()


# In[115]:


locals_ = norm_l_x.지역.unique()
fore_cols2 = ['ds','지역','m2당가']


# In[116]:


X_true = norm_l_x.merge(norm_g_x, 'left', on = 'ds') # 다중회귀모델링 시 사용
X_pred = l_pred.merge(g_pred, 'left', on = 'ds')


# In[117]:


X_pred.drop(['기준금리'], axis=1, inplace=True)

tmp_b = norm_l_x[['ds','지역','분양물량']].set_index('ds').fillna(0).groupby('지역').rolling(12).mean().reset_index()
tmp_i = norm_l_x[['ds','지역','인구추계']].set_index('ds')
tmp_r = event_df[['ds','기준금리_scenario']].set_index('ds')
tmp_r.rename({'기준금리_scenario':'기준금리'},axis=1,inplace=True)
tmp = tmp_b.merge(tmp_i, 'outer', on=['ds','지역'])
tmp = tmp_r.merge(tmp, 'outer', on='ds')

X_pred = X_pred.merge(tmp,'left',['ds','지역'])
X_pred.rename({'주거용건물공사비':'주거용건물공사비지수'},axis=1,inplace=True)


# In[118]:


### 전국단위변수와 MERGE
X_dataset_true = X_true.copy()
X_dataset_pred = X_pred.copy()
X_dataset_true.rename({'주거용건물공사비':'주거용건물공사비지수'},axis=1,inplace=True)
X_dataset_pred.rename({'주거용건물공사비':'주거용건물공사비지수'},axis=1,inplace=True)
y_var = '월별실거래가지수'
local_y['y'] = local_y[y_var]


# In[119]:


## 데이터 트레이닝 기간 세팅
train_st = '2006-01-31'
train_en = '2024-06-30'
test_st = '2024-07-01'
test_en = '2026-06-30'


# In[120]:


def data_set(local,dosi=False,t='train',p='true'):
    if p=='pred':
        pval = '2'
    else:
        pval = ''
    X_data = eval('X_'+t+pval)
    y_data = eval('y_'+t+pval)

    if dosi==False:
        X = scaler.transform(X_data.loc[(X_data.지역==local)].drop(['지역','ds'],axis=1))
        y = y_data.loc[y_data.지역==local]
    else:
        X = scaler.transform(X_data.loc[(X_data.지역.str.split('_').str[0]==local)].drop(['지역','ds'],axis=1))
        y = y_data.loc[y_data.지역.str.split('_').str[0]==local]
    return X, y


# In[121]:


def model_pred(X,y):
    y_pred = model.predict(X)
    a = y_pred.squeeze()
    y_pred = y.copy()
    y_pred['pred'] = a
    y_pred = y_pred.sort_values(by='ds').reset_index(drop=True)
    result = y_pred.set_index('ds')
    return result


# In[176]:


def prepare_dosi_data():
    global local_y_,X_dataset_,X_dataset_p
    X_dataset_ = X_dataset_true.loc[X_dataset_true.지역.str.find('_')!=-1]
    X_dataset_p = X_dataset_pred.loc[X_dataset_pred.지역.str.find('_')!=-1]
    local_y_ = local_y.loc[local_y.지역.str.find('_')!=-1]
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='대구광역시_군위군')&(X_dataset_.ds<'2013-09-30')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='대구광역시_군위군')&(X_dataset_p.ds<'2013-09-30')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[X_dataset_.지역=='전라남도_신안군'].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[X_dataset_p.지역=='전라남도_신안군'].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역.isin(['전라남도_곡성군','전라남도_영암군','전라남도_진도군']))&(X_dataset_.ds<'2006-02-28')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역.isin(['전라남도_곡성군','전라남도_영암군','전라남도_진도군']))&(X_dataset_p.ds<'2006-02-28')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='경상남도_산청군')&(X_dataset_.ds<'2006-02-28')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='경상남도_산청군')&(X_dataset_p.ds<'2006-02-28')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='경상북도_영양군')&(X_dataset_.ds<='2021-12-31')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='경상북도_영양군')&(X_dataset_p.ds<='2021-12-31')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='경상북도_울릉군')&(X_dataset_.ds<='2021-12-31')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='경상북도_울릉군')&(X_dataset_p.ds<'2021-12-31')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='경상북도_청송군')&(X_dataset_.ds<='2006-02-28')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='경상북도_청송군')&(X_dataset_p.ds<='2006-02-28')].index,axis=0,inplace=True)
    X_dataset_.drop(X_dataset_.loc[(X_dataset_.지역=='전라북도_장수군')&(X_dataset_.ds<'2018-08-31')].index,axis=0,inplace=True)
    X_dataset_p.drop(X_dataset_p.loc[(X_dataset_p.지역=='전라북도_장수군')&(X_dataset_p.ds<'2018-08-31')].index,axis=0,inplace=True)


# In[123]:


def equalize_dataframe_rows(X, y):
        len_X = len(X)
        len_y = len(y)
    
        if len_X > len_y:
            # X의 행 수가 더 많은 경우, X의 하위 행을 유지하고 상위 행을 자릅니다.
            X = X.tail(len_y)
        elif len_y > len_X:
            # y의 행 수가 더 많은 경우, y의 하위 행을 유지하고 상위 행을 자릅니다.
            y = y.tail(len_X)
    
        return X, y


# In[124]:


def true_table(local,fore_cols_t):
    global X_dataset, X_train, X_test, y_train, y_test, X_valid, y_valid, y_dataset1, X_dataset1

    # 데이터 준비
    y_dataset = local_y_.loc[(local_y_.지역.str.split('_').str[0] == local) & (local_y_.ds >= train_st) & (local_y_.ds <= test_en)].sort_values(['ds', '지역'])
    X_dataset = X_dataset_.loc[(X_dataset_.지역.str.split('_').str[0] == local) & (X_dataset_.ds >= train_st) & (X_dataset_.ds <= test_en), fore_cols_t].sort_values(['ds', '지역'])

    # 더미 변수 생성
    dosi_dummy = pd.get_dummies(X_dataset.지역)
    X_dataset = pd.concat([X_dataset, dosi_dummy], axis=1)

    if 'm2당가' in fore_cols_t:
        X_dataset.loc[X_dataset.m2당가.isnull(), 'm2당가'] = 0
    else:
        pass

    # 학습 데이터셋과 테스트 데이터셋 준비
    y_dataset1 = y_dataset.loc[(y_dataset.ds >= train_st) & (y_dataset.ds <= train_en)].reset_index(drop=True)
    X_dataset1 = X_dataset.loc[(X_dataset.ds >= train_st) & (X_dataset.ds <= train_en)].reset_index(drop=True)
 
    
    # 데이터프레임의 행 수를 같게 조정
    X_dataset1, y_dataset1 = equalize_dataframe_rows(X_dataset1, y_dataset1)
    
    # 데이터 분할
    X_train, X_test, y_train, y_test = train_test_split(X_dataset1, y_dataset1.fillna(method='bfill'), test_size=0.2, random_state=88)

    # 검증 데이터셋 준비
    X_valid = X_dataset.loc[(X_dataset.ds >= test_st) & (X_dataset.ds <= test_en)].reset_index(drop=True)
    y_valid = y_dataset.loc[(y_dataset.ds >= test_st) & (y_dataset.ds <= test_en)].reset_index(drop=True)

    # 결측값 처리 및 샘플링
    X_valid = X_valid.dropna().sample(frac=1, random_state=27)
    idx = X_valid.index.intersection(y_valid.index)  # 인덱스 교집합 찾기
    X_valid = X_valid.loc[idx]
    y_valid = y_valid.loc[idx]


# In[125]:


def predict_table(local,fore_cols_t):
    global X_dataset_p, y_dataset_p2, X_dataset_p2

    # 데이터 준비
    y_dataset2 = local_y_.loc[(local_y_.지역.str.split('_').str[0] == local) & (local_y_.ds >= train_st) & (local_y_.ds <= test_en)].sort_values(['ds', '지역'])
    X_dataset2 = X_dataset_p.loc[(X_dataset_p.지역.str.split('_').str[0] == local) & (X_dataset_p.ds >= train_st) & (X_dataset_p.ds <= test_en), fore_cols_t].sort_values(['ds', '지역'])

    # 더미 변수 생성
    dosi_dummy = pd.get_dummies(X_dataset2.지역)
    X_dataset2 = pd.concat([X_dataset2, dosi_dummy], axis=1)

    if 'm2당가' in fore_cols_t:
        X_dataset2.loc[X_dataset2.m2당가.isnull(), 'm2당가'] = 0
    else:
        pass

    # 학습 데이터셋과 테스트 데이터셋 준비
    y_dataset_p2 = y_dataset2.loc[(y_dataset2.ds >= train_st) & (y_dataset2.ds <= train_en)].reset_index(drop=True)
    X_dataset_p2 = X_dataset2.loc[(X_dataset2.ds >= train_st) & (X_dataset2.ds <= train_en)].reset_index(drop=True)

    # 데이터프레임을 행 수가 동일하도록 조정
    X_dataset_p2, y_dataset_p2 = equalize_dataframe_rows(X_dataset_p2, y_dataset_p2)
    
    # 데이터 분할
    X_train2, X_test2, y_train2, y_test2 = train_test_split(X_dataset_p2, y_dataset_p2.fillna(method='bfill'), test_size=0.2, random_state=88)

    # 검증 데이터셋 준비
    X_valid2 = X_dataset2.loc[(X_dataset2.ds >= test_st) & (X_dataset2.ds <= test_en)].reset_index(drop=True)
    y_valid2 = y_dataset2.loc[(y_dataset2.ds >= test_st) & (y_dataset2.ds <= test_en)].reset_index(drop=True)

    # 결측값 처리 및 샘플링
    X_valid2 = X_valid2.dropna().sample(frac=1, random_state=27)
    idx2 = X_valid2.index.intersection(y_valid2.index)  # 인덱스 교집합 찾기
    X_valid2 = X_valid2.loc[idx2]
    y_valid2 = y_valid2.loc[idx2]


# In[126]:


def create_model(local):
    global scaler, X_, y_, model
    scaler = StandardScaler()
    scaler.fit(X_dataset.iloc[:, 2:].dropna())
    X_, y_ = data_set(local, dosi=True, t='train', p='true')
    model = Sequential()
    model.add(Dense(64, input_dim=X_.shape[1], activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(16, activation='relu'))
    model.add(Dense(4, activation='relu'))
    model.add(Dense(1))

    optimizer = tf.keras.optimizers.Adam(0.001)
    model.compile(loss='mse', optimizer=optimizer)


# In[127]:


def train_model(local):
    global test_res1
    n_iter = 2
    hist = []
    for n in range(1, n_iter + 1):
        history = model.fit(X_, np.array(y_['y']),
                            epochs=100,
                            validation_split=0.2, verbose=0)
        hist.append(history.history)
        print(f'[{local}] loss: ', history.history['loss'][-1], 'val_loss:', history.history['val_loss'][-1])
    optimizer = tf.keras.optimizers.Adam(0.001)
    model.compile(loss='mse', optimizer=optimizer)

    X, y = data_set(local, dosi=True, t='train', p='true')
    result1 = model_pred(X, y)
    X, y = data_set(local, dosi=True, t='test', p='true')
    result2 = model_pred(X, y)
    X, y = data_set(local, dosi=True, t='valid', p='true')
    result3 = model_pred(X, y)
    test_res1 = pd.concat([result1.reset_index(), result2.reset_index(), result3.reset_index()], axis=0, ignore_index=True).sort_values('ds').set_index('ds')
    return model, hist


# In[128]:


this_YM = datetime.date.today().strftime('%Y_%m')

os.makedirs('model/model_{}'.format(this_YM), exist_ok = True)


# In[ ]:


#WORST

local_list = ["서울특별시", "부산광역시", "대구광역시", "울산광역시", "인천광역시", "전라남도", "대전광역시", "세종특별자치시", "경기도", "광주광역시" ,"충청북도", "충청남도", "전라북도", "경상북도", "경상남도","제주도"]

for local in local_list:
    match local:
        case '서울특별시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리']
        case '부산광역시':  
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리']
        case '대구광역시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '기준금리']
        case '인천광역시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리']
        case '광주광역시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '기준금리']
        case '대전광역시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '기준금리']
        case '울산광역시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', 'm2당가', '분양물량', '기준금리']
        case '세종특별자치시':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '나스닥', '주거용건물공사비지수', '기준금리']
        case '경기도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리']
        case '강원특별자치도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '기준금리']
        case '충청북도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥' ,'m2당가', '분양물량']
        case '충청남도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', '분양물량', '기준금리']
        case '전라북도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '기준금리']
        case '전라남도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'M2', '기준금리']
        case '경상북도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', 'm2당가','기준금리']
        case '경상남도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', 'm2당가','기준금리']
        case '제주도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', '나스닥', 'm2당가','기준금리']
    prepare_dosi_data()
    true_table(local, fore_cols_t)
    predict_table(local, fore_cols_t)
    create_model(local)
    train_model(local)
    model.save(
    'model/model_{}/mod101_{}_{}_{}.h5'.format(
        this_YM,
        datetime.date.today().strftime('%y%m%d'),
        local,
        ind_date
    )
)


# In[1039]:


#WORST

local_list = ["전라북도"]

for local in local_list:
    match local:
        case '전라북도':
            fore_cols_t = ['ds', '지역', '가계대출신규금리', 'm2당가', '나스닥','기준금리']


    prepare_dosi_data()
    true_table(local, fore_cols_t)
    predict_table(local, fore_cols_t)
    create_model(local)
    train_model(local)
    model.save(
    'model/model_{}/mod101_{}_{}_{}.h5'.format(
        this_YM,
        datetime.date.today().strftime('%y%m%d'),
        local,
        ind_date
    )
)


# [STEP4 - 결과파일 산출]
# - 회귀모델 파일 기반으로 지역별 예측값 산출
# - 결과파일 : 시장전망 결과파일(업로드용, 결과검토용)

# In[1040]:


import numpy as np
import pandas as pd
import matplotlib.pylab as plt
import matplotlib as mpl
import matplotlib.font_manager as fm
font_name = fm.FontProperties(fname="C:/Windows/Fonts/malgun.ttf").get_name()
plt.rc("font", family=font_name)
mpl.rcParams["axes.unicode_minus"] = False
from tqdm import tqdm
import time
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import glob,os
from tensorflow.keras.models import load_model
from tensorflow.keras import optimizers
import tensorflow.keras
import keras
import tensorflow as tf
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
from neuralprophet import NeuralProphet,set_random_seed
set_random_seed(27)
import datetime
ind_date = str(datetime.date.today()).replace('-','') # 산출날짜
files = glob.glob('data/*전국단위변수*.xlsx')
file1 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_전처리완료*.xlsx')
file2 = files[np.argmax([os.path.getmtime(f) for f in files])]

files = glob.glob('data/*지역단위변수_월별실거래가*.xlsx')
file3 = files[np.argmax([os.path.getmtime(f) for f in files])]

print(file1)
print(file2)
print(file3)

### 전처리 완료한 데이터셋 input
global_x = pd.read_excel(file1)
local_x = pd.read_excel(file2)
local_y = pd.read_excel(file3)


# In[1041]:


local_y.rename({'평당가':'월별실거래가'},axis=1,inplace=True)


# In[1042]:


### 실거래가 데이터 지수화
local_y['지역'] = local_y.도시+'_'+local_y.구시군
local_y.loc[local_y.지역.isnull(),'지역'] = local_y.도시

local_y.sort_values(['지역','ds'],inplace=True)
local_y.reset_index(drop=True,inplace=True)

local_y['월별실거래가'] = local_y.groupby('지역').월별실거래가.fillna(method='ffill')
local_y['월별실거래가roll'] = list(local_y.groupby(['지역']).월별실거래가.rolling(3).mean())

tmp = local_y[['지역','ds','월별실거래가roll']].dropna().groupby('지역')[['ds']].min().reset_index()
tmp2 = tmp.merge(local_y[['지역','ds','월별실거래가roll']],'left',on=['지역','ds'])
tmp2.rename({'월별실거래가roll':'월별실거래가0'},axis=1,inplace=True)

tmp3 = local_y.merge(tmp2,'left',on=['지역','ds'])
tmp3['월별실거래가0'] = tmp3.groupby(['지역']).월별실거래가0.fillna(method='ffill')
tmp3['월별실거래가지수'] = tmp3.월별실거래가roll / tmp3.월별실거래가0

local_y = local_y.merge(tmp3[['지역','ds','월별실거래가지수']], 'left', on = ['지역','ds'])


# In[1043]:


### 데이터 사용 기간 설정 (추산된 데이터 제한용)
y = datetime.date.today().year
m = datetime.date.today().month

### 예측 기간 설정
pred_end = str(datetime.datetime(y+1,m,1) - datetime.timedelta(days=1))[:10]

futureindex = pd.date_range(start = min(global_x.ds), end = pred_end, freq='M')


# In[1044]:


### event 데이터 input (기준금리의 등락으로 생성한 event 데이터)
files = glob.glob('data/*이벤트날짜*.xlsx')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
print(file)

event_df = pd.read_excel(file)

event_df.기준금리.fillna(0,inplace=True)
event_df.event.fillna('freeze',inplace=True)


# In[1045]:


norm_g_x = global_x.reset_index(drop=True)


# In[1046]:


g_pred = pd.read_csv('data/g_pred_20260713.csv')


# In[1047]:


local_x.rename({'인구추계_interpolate':'인구추계'},axis=1,inplace=True)


# In[1048]:


### 지역단위변수 예측
local_x['지역'] = local_x.도시+'_'+local_x.구시군
local_x.loc[local_x.지역.isnull(),'지역'] = local_x.도시

norm_l_x = local_x[['ds','지역','인구추계','m2당가','분양물량']]
norm_l_x['분양물량'] = norm_l_x.분양물량.fillna(0)

locals_ = norm_l_x.지역.unique()
#fore_cols2 = norm_l_x.columns
fore_cols2 = ['ds','지역','m2당가']


# In[1049]:


l_pred = pd.read_csv('data/l_pred_20260714.csv')


# In[1050]:


### 전국단위변수, 지역단위변수 merge
X_true = norm_l_x.merge(norm_g_x, 'left', on = 'ds') # 다중회귀모델링 시 사용
X_pred = l_pred.merge(g_pred, 'left', on = 'ds')

### tmp ds 칼럼 타입 변경 202507
tmp['ds'] = pd.to_datetime(tmp['ds'])


# In[1051]:


### 예측데이터의 변수 중 미래 데이터(분양물량, 인구추계) 및 시나리오 데이터(기준금리)는 실제값 사용
#X_pred.drop(['분양물량','인구추계','기준금리'], axis=1, inplace=True)
X_pred.drop(['기준금리'], axis=1, inplace=True)

tmp_b = norm_l_x[['ds','지역','분양물량']].set_index('ds').fillna(0).groupby('지역').rolling(12).mean().reset_index()
tmp_i = norm_l_x[['ds','지역','인구추계']].set_index('ds')
tmp_r = event_df[['ds','기준금리_scenario']].set_index('ds')
tmp_r.rename({'기준금리_scenario':'기준금리'},axis=1,inplace=True)
tmp = tmp_b.merge(tmp_i, 'outer', on=['ds','지역'])
tmp = tmp_r.merge(tmp, 'outer', on='ds')
tmp['ds'] = tmp['ds'].astype(str)
X_pred = X_pred.merge(tmp,'left',['ds','지역'])


# In[1052]:


X_pred.rename({'주거용건물공사비':'주거용건물공사비지수'},axis=1,inplace=True)


# In[1053]:


y_var = '월별실거래가지수'
local_y['y'] = local_y[y_var]


# In[1054]:


### 수정X (modeling 시 scaler를 사용함에 따라 반드시 맞춰줘야 함..)
train_st = '2006-01-31'
train_en = '2022-12-31'
test_st = '2023-01-01'
test_en = pred_end


# In[1055]:


fore_cols1 = list(g_pred.columns.drop('기준금리'))
fore_cols2 = list(l_pred.columns)


# In[1056]:


fore_cols3 = ['분양물량','공급물량','기준금리','인구추계']


# In[1057]:


fore_cols_t = ['ds','지역'] + fore_cols1[1:] + fore_cols2[2:] + fore_cols3
fore_cols_t


# In[1058]:


# model_250707  
cols1 = dict({'서울특별시':['가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리'], # 333
'인천광역시':['가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리'], # 333_2
'경기도':['가계대출신규금리', 'm2당가', '기준금리'], # 333
'충청남도':['가계대출신규금리', 'm2당가', 'M2', '기준금리'], # 333_3
'대전광역시':['가계대출신규금리', 'M2', '기준금리'], # 333_3
'대구광역시':['가계대출신규금리', '기준금리', '분양물량', 'm2당가', 'M2'], # 333_2
'울산광역시':['가계대출신규금리', '나스닥', 'm2당가', '분양물량', '기준금리'], # 333_4
# '전남광주통합특별시':['가계대출신규금리', 'M2', '기준금리'],
'광주광역시':['가계대출신규금리', 'M2', '기준금리'], # 333_2
'세종특별자치시':['가계대출신규금리', 'M2', '나스닥', '주거용건물공사비지수', '기준금리'], # 333_2
'강원특별자치도':['가계대출신규금리', 'm2당가', '분양물량'], # 333_5
'경상남도':['가계대출신규금리', '나스닥' ,'m2당가', '분양물량'], # 333_6
'경상북도':['가계대출신규금리', '나스닥' ,'m2당가', '분양물량'], # 333_4
'전라남도':['가계대출신규금리', 'M2', '기준금리'], # v
'부산광역시':['가계대출신규금리', '나스닥', '주거용건물공사비지수', 'm2당가', '분양물량', '기준금리'], # 333_4
'전라북도':['가계대출신규금리', 'm2당가', '나스닥','기준금리'], # 333_5
'충청북도':['가계대출신규금리', '나스닥' ,'m2당가', '분양물량'], # 333_2
'제주도':['가계대출신규금리', '나스닥', 'm2당가','기준금리']}) # 333_3


# In[1059]:


X_pred['m2당가'] = X_pred.groupby('지역').m2당가.fillna(method='ffill')


# In[1060]:


X_pred['도시'] = X_pred.지역.str.split('_').str[0]
X_pred['구시군'] = np.nan
X_pred.loc[X_pred.도시!=X_pred.지역,'구시군'] = X_pred.loc[X_pred.도시!=X_pred.지역].지역.str.split('_').str[1]
X_pred1 = X_pred.loc[X_pred.구시군.notnull()]

X_pred1 = X_pred1[~X_pred1.지역.str.contains('전라남도_신안')] # 전남문제해결코드


# In[1061]:


import h5py
print(h5py.__version__)


# In[1062]:


cols1.keys()


# In[1063]:


result1 = pd.DataFrame()

for local in list(cols1.keys()):
    files = glob.glob('model/model_2026_07/mod*_{}*.h5'.format(local))
    mod = files[np.argmax([os.path.getmtime(f) for f in files])]
    model = load_model(mod, compile=False)
    optimizer = tf.keras.optimizers.Adam(0.001)
    model.compile(loss='mse', optimizer=optimizer, run_eagerly=True)

    fore_cols_t = ['ds', '지역'] + cols1[local]

    X_dataset = X_pred1.loc[(X_pred1.도시 == local) & (X_pred1.ds >= train_st) & (X_pred1.ds <= test_en), fore_cols_t].sort_values(['ds', '지역'])
    
    if 'm2당가' in fore_cols_t:
        X_dataset.loc[X_dataset.m2당가.isnull(), 'm2당가'] = 0
    else:
            pass

    y_dataset = local_y.copy()

    dosi_dummy = pd.get_dummies(X_dataset.지역)
    dosi_cols = list(dosi_dummy.columns)
    X_dataset = pd.concat([X_dataset, dosi_dummy], axis=1)

    X_dataset_ = X_dataset.loc[(X_dataset.ds >= train_st) & (X_dataset.ds <= train_en)]

    scaler = StandardScaler()
    scaler.fit(X_dataset_.iloc[:, 2:])
    X_dataset.iloc[:, 2:] = scaler.transform(X_dataset.iloc[:, 2:])

    # 디버깅을 위한 출력문 추가
    print(f"Local: {local}")
    print(f"Model expected input shape: {model.input_shape}")
    print(f"X_dataset shape before prediction: {X_dataset[cols1[local] + dosi_cols].shape}")
    print(f"Columns used for prediction: {cols1[local] + dosi_cols}")

    # 입력 형태가 모델의 기대 입력 형태와 일치하는지 확인
    try:
        result_ = model.predict(X_dataset[cols1[local] + dosi_cols])
        X_dataset['y_pred'] = result_.squeeze()
        result_ = X_dataset[['ds', '지역', 'y_pred']]

        result1 = pd.concat([result1, result_], axis=0, ignore_index=True)
    except ValueError as e:
        print(f"Error during prediction for local {local}: {e}")
        continue


# In[1064]:


result1['도시'] = result1['지역'].str.split('_').str[0]

dosi_result = result1.pivot_table(index=['도시','ds'], values='y_pred').reset_index()
total = result1.groupby('ds').y_pred.mean().reset_index()
total['지역'] = '전국'
dosi_result.rename({'도시':'지역'}, axis=1, inplace=True)
result = pd.concat([total, dosi_result, result1.drop(['도시'],axis=1)], axis=0)


# In[1065]:


# 저장경로 생성
os.makedirs('result/result_{}'.format(datetime.date.today().strftime('%Y%m')), exist_ok = True)


# In[1066]:


### 시장전망 예측치 RAW output
result.to_excel('result/result_202607/시장전망_예측_{}.xlsx'.format(ind_date), index=False)


# In[1067]:


### 후처리 작업 변경(2024-04-30)

### 월별실거래가 후처리 작업
result['연도'] = result.ds.astype(str).str[:4]
result['월'] = result.ds.astype(str).str.split('-').str[1].astype(int)
result2 = result.copy()
#result2.loc[result2.지역=='경상북도_군위군','지역'] = '대구광역시_군위군'
local_y['ds'] = local_y['ds'].astype(str)
result2 = result2.merge(local_y[['지역','ds','y','월별실거래가']],'left',on=['지역','ds'])

result3 = result2.sort_values(['지역','ds'],ignore_index=True)

##### 2025 - 4 - 8 추가부분
feb_values = result3[result3['ds'] == '2025-02-28'][['지역', 'y', '월별실거래가']].rename(
    columns={'y': 'y_feb', '월별실거래가': 'real_feb'}
)

result3.loc[result3['ds'] == '2025-03-31', ['y', '월별실거래가']] = (
    result3[result3['ds'] == '2025-03-31']
    .merge(feb_values, on='지역', how='left')[['y_feb', 'real_feb']].values
)

##### 2025 - 4 - 8 추가부분
### 분기 데이터로 전환
result3['분기'] = result3.월 % 3
result3 = result3.loc[result3.분기==0]
result3['분기'] = result3.월/3
result3['시점'] = result3.연도+'Q'+result3.분기.astype(int).astype(str)

### 예측치의 변동률 계산
result3['변동률_pred'] = result3.groupby(['지역']).y_pred.diff(1) / result3.groupby(['지역']).y_pred.shift(1)
result3.sort_values(['지역','ds'], inplace=True)
result3.reset_index(drop=True, inplace=True)

### 실제값의 변동률 계산
result3['변동률'] = result3.groupby(['지역']).y.diff(1) / result3.groupby(['지역']).y.shift(1)
result3.sort_values(['지역','ds'], inplace=True)
result3.reset_index(drop=True, inplace=True)

### 실제값+예측치의 변동률
idx = result3.loc[result3.변동률.isnull()].index
result3.loc[idx,'변동률'] = result3.loc[idx,'변동률_pred']

### 예측치 변동률 지수평활화
for l in tqdm(list(result3.지역.unique())):
    idx = result3.loc[result3.지역==l].index
    try:
        model = SimpleExpSmoothing(result3.loc[idx].변동률.dropna()).fit(smoothing_level = 0.15)
        y_pred_tmp = model.predict(0)
        result3.loc[idx,'변동률'] = y_pred_tmp
    except:
        pass

### 실제값에 변동률 적용하여 예측치 추가
idx = result3.loc[result3.월별실거래가.isnull()].index
for i in idx:
    result3.loc[i,'월별실거래가'] = result3.loc[i-1,'월별실거래가'] * (1 + result3.loc[i,'변동률'])

# result3.drop(['y_pred','변동률'],axis=1,inplace=True)
# result3.rename({'월별실거래가':'매매평당가'},axis=1,inplace=True)


# In[1068]:


local_y.loc[local_y.지역=='전라남도'].set_index('ds').월별실거래가.plot()
result3.loc[result3.지역=='전라남도'].set_index('ds').월별실거래가.plot()


# In[1069]:


result3.loc[(result3.ds>='2024-04-01')&(result3.ds<='2024-10-01')].변동률.plot.hist()


# In[1070]:


result3.to_excel('result/result_202607/시장전망_예측_202607_rev2_평활화_worst.xlsx',index=False)


# In[1071]:


result3.drop(['y_pred','변동률','변동률_pred'],axis=1,inplace=True)
result3.rename({'월별실거래가':'매매평당가'},axis=1,inplace=True)


# In[1072]:


### 예측 분기
pred_qt = sorted(result3.시점.unique())[-4:]
last_qt = pred_qt[-1]

pred_qt


# In[1073]:


### 추가 변수 작업
### 변동률
result3['매매평당가_변동률'] = result3.groupby('지역').매매평당가.diff(1) / result3.groupby('지역').매매평당가.shift(1) *100

result3['ds2'] = result3.시점.astype('period[Q]')
result4 = result3.set_index('ds2')

### 장기추세
from statsmodels.tsa.filters.hp_filter import hpfilter
for l in list(result4.지역.unique()):
    tmp = result4.loc[(result4.지역==l)&(~result4.시점.isin(pred_qt))].매매평당가.dropna() #&(~result4.시점.isin(pred_qt))
    try:
        c,t = hpfilter(tmp)
        result4.loc[result4.지역==l,'매매평당가_장기추세'] = t.rename('매매평당가_장기추세')
    except:
        result4.loc[result4.지역==l,'매매평당가_장기추세'] = np.nan
result5 = result4.reset_index(drop=True)

### 순환변동치
result5['매매평당가_순환변동치'] = result5.매매평당가 - result5.매매평당가_장기추세
result5.sort_values(['지역','시점'],inplace=True)

### X축값
result5['매매평당가_shft'] = result5.groupby('지역').매매평당가.shift(11)
from numpy_financial import rate
for i in tqdm(result5.index):
    if result5.loc[i,'시점'] in pred_qt:
        pass
    else:
        result5.loc[i,'X축값'] = rate(11,0,-result5.loc[i,'매매평당가_shft'],result5.loc[i,'매매평당가']) * 100

### 입주예정물량
files = glob.glob('data/*입주물량*.csv')
file = files[np.argmax([os.path.getmtime(f) for f in files])]
print(file)
d1 = pd.read_csv(file,dtype={'연도':str}) #연간입주물량
idx = d1.loc[d1.구시군.isnull()].index
d1.loc[idx, '지역'] = d1.도시
idx = d1.loc[d1.구시군.notnull()].index
d1.loc[idx, '지역'] = d1.도시+'_'+d1.구시군

### 지역코드 추가
d2 = pd.read_csv('data/지역기본_260709.csv', dtype={'법정동코드':str})
idx = d2.loc[d2.구시군.isnull()].index
d2.loc[idx, '지역'] = d2.도시
idx = d2.loc[d2.구시군.notnull()].index
d2.loc[idx, '지역'] = d2.도시+'_'+d2.구시군

result6 = result5.drop(['월','매매평당가_shft'],axis=1).merge(d2[['지역','법정동코드']], 'left', on='지역')
# result6 = result6.merge(d1[['지역','연도','연간입주물량']], 'left', on=['지역','연도']) ㅈㅇ
result6 = result6.merge(d1[['지역','연도','입주물량']], 'left', on=['지역','연도'])
# result6.연간입주물량.fillna(0,inplace=True) ㅈㅇ
result6.입주물량.fillna(0,inplace=True)


# In[1074]:


### 업로드용 파일 output
# result7 = result6.loc[result6.시점<=last_qt,['연도','분기','법정동코드','매매평당가','매매평당가_변동률','매매평당가_장기추세','매매평당가_순환변동치','연간입주물량','X축값']]
result7 = result6.loc[result6.시점<=last_qt,['연도','분기','법정동코드','매매평당가','매매평당가_변동률','매매평당가_장기추세','매매평당가_순환변동치','입주물량','X축값']]
result7.rename({'연도':'기준년도','분기':'기준분기','법정동코드':'지역코드'},axis=1,inplace=True)



# In[1075]:


# 전북 지역코드 수정(업로드용)
mask = result7['지역코드'].str[:2] == '45'
result7.loc[mask, '지역코드'] = result7.loc[mask, '지역코드'].str.replace('45', '52', 1)


# In[1076]:


result7['기준분기'] = result7['기준분기'].astype(int)
result7.rename(columns = {"입주물량":"연간입주물량"}, inplace = True)


# In[1077]:


### jj 업로드용 형식 맞추기
result7[result7['지역코드'].isnull()]


# In[1078]:


result7.to_excel('result/result_202607/시장전망_{}_업로드용_20260709.xlsx'.format(ind_date),index=False)
result7.to_csv('result/result_202607/시장전망_{}_업로드용_20260709.csv'.format(ind_date),index=False)


# In[1079]:


result6.loc[result6.시점>='2022Q1'].to_excel('result/result_202607/시장전망_{}_결과검토용_20260709.xlsx'.format(ind_date),index=False)


# In[ ]:




