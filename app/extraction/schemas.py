# app/extraction/schemas.py
invoice_schema = {
 "type":"object",
 "properties":{
  "invoice_number":{"type":"string"},
  "invoice_date":{"type":"string"},
  "vendor":{"type":"string"},
  "total_amount":{"type":"number"},
  "currency":{"type":"string"},
  "line_items":{"type":"array","items":{
     "type":"object",
     "properties":{
       "description":{"type":"string"},
       "quantity":{"type":"number"},
       "unit_price":{"type":"number"},
       "amount":{"type":"number"}
     },
     "required":["description","amount"]
  }}
 },
 "required":["vendor","total_amount"]
}

contract_schema = {
 "type":"object",
 "properties":{
  "parties":{"type":"array","items":{"type":"string"}},
  "effective_date":{"type":"string"},
  "term":{"type":"string"},
  "termination":{"type":"string"},
  "governing_law":{"type":"string"},
  "risks":{"type":"array","items":{"type":"string"}},
  "obligations":{"type":"array","items":{"type":"string"}}
 }
}
