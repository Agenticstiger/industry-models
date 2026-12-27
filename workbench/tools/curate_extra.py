# Jurisdiction consistency pass: a product is UK/US only when the taxonomy text names a UK/US-defined
# scheme or regulator; otherwise it takes the EU default (rule stated in the authoring brief).
rule(["DP095", "DP096", "DP097", "DP100", "DP101", "DP106", "DP107", "DP108", "DP111", "DP119", "DP120",
      "DP122", "DP123", "DP143", "DP144", "DP145"], "juris", "EU",
     "Taxonomy text names no UK-defined scheme or regulator (generic retail, identity or lending data, or the EU PSD2 regime), so the EU default applies.")
rule(["DP278"], "juris", "EU",
     "ETF creation/redemption flows are not defined by a US scheme in the taxonomy text; EU default applies.")
rule(["DP261"], "juris", "US",
     "Taxonomy text references the NBBO, a US Reg NMS construct.")
rule(["DP262"], "juris", "US",
     "Taxonomy text names the SIP (Securities Information Processor), the US consolidated-tape mechanism.")
rule(["DP329"], "juris", "US",
     "Sponsored repo is cleared through FICC, a US clearing service named in the taxonomy text.")
rule(["DP383"], "juris", "US",
     "CCAR (US Federal Reserve) is the first-named regime in the taxonomy text; first-named rule applies.")
rule(["DP326"], "juris", "UK",
     "CASS is the UK FCA client-assets regime named in the product name.")
