#!/usr/bin/env python3
"""Zet de structured data (schema.org) op alle pagina's, op basis van de zichtbare tekst.
Draai dit na elke wijziging aan titel, omschrijving of FAQ: python3 scripts/schema.py"""
import glob, html, json, os, re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def rd(p): return open(p).read()
def wr(p, s): open(p, 'w').write(s)
files = glob.glob('public/*.html') + glob.glob('public/fr/*.html')

# --- schema ---
B='https://tomdelille.be'
def clean(x): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).replace(' .','.').replace(' ,',',').strip()
def practice(fr):
    return {"@type":["MedicalBusiness","LocalBusiness"],"@id":B+"/#praktijk","name":"Osteopaat Tom De Lille","alternateName":["Osteopathie Tom De Lille","Ostéopathe Tom De Lille"],
 "description":"Cabinet d'ostéopathie à Knokke-Heist, pour adultes, enfants et bébés. Spécialisé en ostéopathie cranio-sacrée." if fr else "Osteopathiepraktijk in Knokke-Heist voor volwassenen, kinderen en baby's. Gespecialiseerd in cranio-sacrale osteopathie.",
 "url":B+("/fr/" if fr else "/"),"telephone":"+3250621567","email":"delille.tom@gmail.com",
 "image":[B+"/assets/img/osteopathie-knokke-behandeltafel.webp",B+"/assets/img/osteopaat-knokke-behandelkamer.webp",B+"/assets/img/tom-de-lille-osteopaat-behandeling.webp"],
 "address":{"@type":"PostalAddress","streetAddress":"Helmweg 14","postalCode":"8300","addressLocality":"Knokke-Heist","addressRegion":"West-Vlaanderen","addressCountry":"BE"},
 "geo":{"@type":"GeoCoordinates","latitude":51.3426,"longitude":3.2923},"hasMap":"https://goo.gl/maps/xVobkguwDfuqCPJr7",
 "paymentAccepted":"Cash, Bancontact","currenciesAccepted":"EUR","knowsLanguage":["nl","fr"],
 "areaServed":[{"@type":"Place","name":n} for n in ["Knokke-Heist","Knokke","Heist","Duinbergen","Westkapelle","Ramskapelle","Sluis"]],
 "founder":{"@id":B+"/#tom"},"employee":{"@id":B+"/#tom"},
 "sameAs":["https://osteopathie.be/en/patient/trouver-osteopathe/tom-de-lille","https://www.doctoranytime.be/en/d/osteopath/tom-de-lille"],
 "hasOfferCatalog":{"@type":"OfferCatalog","name":"Ostéopathie" if fr else "Osteopathie","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":n,"url":B+u}} for n,u in ([("Ostéopathie pour adultes","/fr/pour-qui"),("Ostéopathie cranio-sacrée","/fr/osteopathie"),("Ostéopathie pour bébés et enfants","/fr/bebe-et-enfant")] if fr else [("Osteopathie voor volwassenen","/voor-wie"),("Cranio-sacrale osteopathie","/osteopathie"),("Osteopathie voor baby's en kinderen","/baby-en-kind")])]}}
def person(fr):
    return {"@type":"Person","@id":B+"/#tom","name":"Tom De Lille","jobTitle":"Ostéopathe D.O." if fr else "Osteopaat D.O.","url":B+("/fr/a-propos" if fr else "/over-mij"),"image":B+"/assets/img/tom-de-lille-osteopaat-behandeling.webp","worksFor":{"@id":B+"/#praktijk"},
 "alumniOf":[{"@type":"CollegeOrUniversity","name":"KU Leuven"},{"@type":"EducationalOrganization","name":"COOC"}],
 "memberOf":[{"@type":"Organization","name":n} for n in ["Belgische Vereniging van Osteopaten (BVBO)","Osteopathic Cranial Academy","SCTF-Be","IEOS","EurOCA"]],"knowsLanguage":["nl","fr"],
 "knowsAbout":["Ostéopathie","Ostéopathie cranio-sacrée","Anatomie crânienne"] if fr else ["Osteopathie","Cranio-sacrale osteopathie","Craniale anatomie"]}
for f in files:
    k=f[len('public/'):-5]
    if k=='404': continue
    fr=k.startswith('fr/'); s=rd(f); s=re.sub(r'<script type="application/ld\+json">.*?</script>\n?','',s,flags=re.S)
    url=re.search(r'rel="canonical" href="([^"]*)',s)[1]; title=clean(re.search(r'<title>(.*?)</title>',s)[1]); desc=html.unescape(re.search(r'name="description" content="([^"]*)',s)[1])
    typ={'over-mij':'ProfilePage','fr/a-propos':'ProfilePage','faq':'FAQPage','fr/faq':'FAQPage','afspraak':'ContactPage','fr/rendez-vous':'ContactPage'}.get(k,'WebPage')
    pg={"@type":typ,"@id":url+"#pagina","url":url,"name":title,"description":desc,"inLanguage":"fr-BE" if fr else "nl-BE","isPartOf":{"@id":B+"/#website"},"about":{"@id":B+"/#praktijk"}}
    if typ=='ProfilePage': pg["mainEntity"]={"@id":B+"/#tom"}
    if typ=='FAQPage':
        qa=re.findall(r'<button class="faq-q">(.*?)<span class="icon">.*?<div class="faq-a-inner">(.*?)</div></div>',s,re.S); assert len(qa)>8,len(qa)
        pg["mainEntity"]=[{"@type":"Question","name":clean(q),"acceptedAnswer":{"@type":"Answer","text":clean(a)}} for q,a in qa]
    g=[{"@type":"WebSite","@id":B+"/#website","url":B+"/","name":"Osteopaat Tom De Lille","publisher":{"@id":B+"/#praktijk"},"inLanguage":["nl-BE","fr-BE"]},practice(fr),person(fr),pg]
    cr=re.search(r'<div class="panel-breadcrumb">.*?<span>(.*?)</span>\s*</div>',s,re.S)
    if cr:
        pg["breadcrumb"]={"@id":url+"#kruimelpad"}
        g.append({"@type":"BreadcrumbList","@id":url+"#kruimelpad","itemListElement":[{"@type":"ListItem","position":1,"name":"Accueil" if fr else "Home","item":B+("/fr/" if fr else "/")},{"@type":"ListItem","position":2,"name":clean(cr[1]),"item":url}]})
    s=s.replace('</head>','<script type="application/ld+json">\n'+json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False,indent=1).replace('</','<\\/')+'\n</script>\n</head>',1)
    wr(f,s)
