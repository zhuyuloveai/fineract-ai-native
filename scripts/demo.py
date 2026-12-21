"""One-time synthetic examples. Only talks to this loopback demo."""
import os,json,base64,datetime,sys,urllib.request,urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo
server='http://127.0.0.1:8080/api/v1'
client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def request(path,data=None,method=None):
    headers={'Content-Type':'application/json','Fineract-Platform-TenantId':'default','Authorization':'Basic '+base64.b64encode((os.environ["FINERACT_DEMO_USER"]+":"+os.environ["FINERACT_DEMO_PASSWORD"]).encode()).decode()}
    r=urllib.request.Request(server+path,None if data is None else json.dumps(data).encode(),headers,method=method)
    try:
        with client.open(r,timeout=40) as res:return json.load(res)
    except urllib.error.HTTPError as e:
        raise RuntimeError((path,e.code,e.read(1600).decode())) from None
def show(i):
    row=request(f'/loans/{i}?associations=transactions')
    print(i,row['clientName'],row['accountNo'],row['status']['value'],row['currency']['code'],row['approvedPrincipal'],row.get('summary',{}).get('principalDisbursed'))
def seed():
    if request('/clients?limit=1')['totalFilteredRecords']!=0:
        sys.exit('Only seed an empty demo.')
    currencies=request('/currencies')
    enabled=[c['code'] for c in currencies['selectedCurrencyOptions']]
    if 'CNY' not in enabled:request('/currencies',{'currencies':[*enabled,'CNY']},'PUT')
    if not request('/paymenttypes'): request('/paymenttypes',{'name':'现金','isCashPayment':True,'position':1})
    today=datetime.datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%d %B %Y')
    fmt=dict(locale='en',dateFormat='dd MMMM yyyy')
    common=dict(**fmt,principal=1000,numberOfRepayments=6,repaymentEvery=1,repaymentFrequencyType=2,interestRatePerPeriod=0.5,amortizationType=1,interestType=0,interestCalculationPeriodType=1,transactionProcessingStrategyCode='mifos-standard-strategy')
    prod=request('/loanproducts',dict(**common,name='个人消费贷 · 六期体验',shortName='CNY6',currencyCode='CNY',digitsAfterDecimal=2,interestRateFrequencyType=2,accountingRule=1,daysInYearType=1,daysInMonthType=1,isInterestRecalculationEnabled=False))['resourceId']
    for name,draw in [('林悦',0),('陈远',400),('周宁',1000),('测试甲',0),('测试乙',400)]:
        person=request('/clients',dict(**fmt,officeId=1,firstname=name,lastname='体验',legalFormId=1,active=True,activationDate=today))['clientId']
        loan=request('/loans',dict(**common,clientId=person,productId=prod,loanTermFrequency=6,loanTermFrequencyType=2,expectedDisbursementDate=today,submittedOnDate=today,loanType='individual'))['loanId']
        if draw:
            request(f'/loans/{loan}?command=approve',dict(**fmt,approvedOnDate=today))
            request(f'/loans/{loan}?command=disburse',dict(**fmt,actualDisbursementDate=today,transactionAmount=draw))
        show(loan)
if __name__=='__main__':
    if sys.argv[1:]==['seed']:seed()
    elif sys.argv[1:]==['list']:
        for l in request('/loans?limit=20')['pageItems']:show(l['id'])
    else:sys.exit('demo.py list | seed')
