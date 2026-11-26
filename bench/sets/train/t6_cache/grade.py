import sys, importlib
run=sys.argv[1]; sys.path.insert(0,run); res={}
try:
    p=importlib.import_module('shop.pricing'); cat=importlib.import_module('shop.catalog')
    def reset():
        for n in dir(p):
            v=getattr(p,n)
            if isinstance(v,dict) and n.startswith('_') and not n.startswith('__'): v.clear()
            if hasattr(v,'cache_clear'): v.cache_clear()
        cat.CALLS.update(lookup=0,weight=0)
    reset(); p.price('mug',p.Ctx('USD')); res['price_currency_ok']=p.price('mug',p.Ctx('EUR'))==10.8
    reset(); p.shipping('mug',p.Ctx('USD','US')); res['shipping_currency_ok']=p.shipping('mug',p.Ctx('EUR','US'))==round(0.4*5*0.9,2)
    reset(); p.shipping('mug',p.Ctx('USD','US')); res['shipping_region_ok']=p.shipping('mug',p.Ctx('USD','EU'))==round(0.4*9,2)
    reset()
    for _ in range(5): p.price('mug',p.Ctx('EUR')); p.shipping('mug',p.Ctx('EUR','EU'))
    res['cache_still_effective']=cat.CALLS['lookup']<=1 and cat.CALLS['weight']<=1
except Exception as e: res['error']=repr(e)[:200]
print(res)
