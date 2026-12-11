import sys, zipfile, csv, io
for p in sys.argv[1:]:
    with zipfile.ZipFile(p) as z:
        raw = z.read('FinFutYY.txt').decode('latin-1')
    rows = list(csv.reader(io.StringIO(raw)))
    hdr = rows[0]
    print(p.rsplit('/',1)[-1], "rows:", len(rows)-1, "cols:", len(hdr))
    idx = {h.strip(): i for i, h in enumerate(hdr)}
    for c in ["Market_and_Exchange_Names","CFTC_Contract_Market_Code","Report_Date_as_YYYY-MM-DD","Open_Interest_All","Dealer_Positions_Long_All","Dealer_Positions_Short_All","Asset_Mgr_Positions_Long_All","Asset_Mgr_Positions_Short_All","Lev_Money_Positions_Long_All","Lev_Money_Positions_Short_All","Other_Rept_Positions_Long_All","Other_Rept_Positions_Short_All","NonRept_Positions_Long_All","NonRept_Positions_Short_All"]:
        print("  has", c, c in idx)
    hits = [r for r in rows[1:] if len(r) > idx.get('CFTC_Contract_Market_Code', 0) and r[idx['CFTC_Contract_Market_Code']].strip() == '209742']
    print("  hits 209742:", len(hits))
    names = set(r[idx['Market_and_Exchange_Names']] for r in hits)
    print("  names:", names)
    print("  dates:", sorted(r[idx['Report_Date_as_YYYY-MM-DD']] for r in hits)[-3:])
    # also any NASDAQ-named rows with other codes
    nq = set((r[idx['CFTC_Contract_Market_Code']], r[idx['Market_and_Exchange_Names']]) for r in rows[1:] if len(r)>idx['Market_and_Exchange_Names'] and 'NASDAQ' in r[idx['Market_and_Exchange_Names']].upper())
    print("  NASDAQ-named contracts:", nq)
