import csv 
import re 
import sys


def validate_records(row : list , record_no : int , mapping : dict) -> tuple[dict , list ]:
        record_errors=[] # to store the errors for each Row/Record 

        if not row: # when csv.reader reads an EMPTY LINE anywhere in the file - returns it as EMPTY LIST.. so:
                record_errors.append(f" at row {record_no}, empty line detected, treating it as invalid, skipping it")
                return {"record_no":record_no,"rejection_reasons":record_errors},record_errors
                

        if len(row) !=len(mapping): # should have exactly 4 columns , else Invalid  
            
            record_errors.append(f"row {record_no} has invalid number of columns.. skipping it ")
            return {"record_no":record_no,"rejection_reasons":record_errors},record_errors
            
        prod_id=row[mapping["product_id"]]
        prod_name=row[mapping["name"]]
        prod_qty=row[mapping["quantity"]]
        prod_price=row[mapping["price"]]

        fields = [("product_id",prod_id),("name",prod_name),
        ("quantity",prod_qty),("price",prod_price)]

         # Blank / Empty field validation :- 

        for fieldname,val in fields: 

            if not val.strip(): # takes into account Empty strings + newline/blank Strings
                record_errors.append(f"{fieldname} is a blank/empty field")
       

        #  Quantitity Validation:-


        curr_qty=prod_qty
        curr_qty = curr_qty.strip()
        if curr_qty: # perform the quantity validation if the field is Non Blank 

            try:
              
                if "_" in curr_qty: # for inputs like 1_00 since int() accepts them and converts them to 100 which we dont want since Underscores not allowed 
                    record_errors.append("Underscores not allowed in Quantity")
                
                elif  curr_qty[0]=='-':  # case only for the input - "-0" 
                       record_errors.append("Quantity cannot be negative")
                
                else:
                   curr_qty= int(curr_qty)
                   if curr_qty <0:
                       record_errors.append("quantity is negative ")
                     
            except ValueError:
                record_errors.append("quantity is float/alphabet form")

        # for the PRICE Validation :-

        #1. cant be negative , alphabetical 
        #2. cant allow more than 2 numbers after decimal point 
        #3.should retain the string representation of the price, i.e 12.50 shdn't be taken as 12.5

        curr_price=prod_price.strip() # retaining price as String to avoid 12.50 to be counted as 12.5 

        if curr_price: # perform numeric format validation when the field is Non Blank 

            if not re.fullmatch(r"\d+(?:\.\d{1,2})?",curr_price):
               record_errors.append("price value is Invalid")

        # Processed_record dictionary formation to return it 
        processed_record={}

        if len(record_errors)==0:
            curr_qty=str(curr_qty) # converting back to String form to save the Normalised form 

            processed_record={"record_no":record_no,"product_id":prod_id,"name":prod_name,"quantity":curr_qty,"price":curr_price} #storing the dict with Corrected and Normalised field values 

        else:
            processed_record={"record_no":record_no,"product_id":prod_id,"name":prod_name,"quantity":prod_qty,"price":prod_price,"rejection_reasons":record_errors}
          
        return processed_record , record_errors
        
    
def process_records(rows , mapping : dict )  ->  tuple[list ,list ]:   # taking rows as the csv.reader Object rather than a List of lists to avoid loading the entire CSV file into the RAM memory first 

    
    accepted_records=[]
    rejected_records=[] 
        
    for record_no , row in enumerate(rows , 1): # if CSV file contains ONLY the header row( no data rows ) , the rows object simply is an empty Iterator and hence the loop executes 0 times since there are no items to execute  
    
       
            processed_record , record_errors  = validate_records(row ,record_no , mapping)

            if len(record_errors)==0:   # can also do : "if record_errors:" since this means that record-errors List is not empty and hence rejected_records List will be appended 
                  accepted_records.append(processed_record)
            else:
                  rejected_records.append(processed_record)
    
    
    return accepted_records,rejected_records    




def validate_headers(header): # ----- # Following Guard Clause Pattern --- much BETTER,CLEANER than nested if else pattern , much closer to real Software Enginering
         
        #   Guard 1: Empty header  
        if not header:  
           return None , "Header can't be empty"
        
        # Guard 2 : Capitalization Rule 
        if any(col != col.lower() for col in header) :  
                return None , "Headers must be all lowercase"

        
        req_headers=('name','quantity','product_id','price') # Used TUPLE to maintain an ORDER in which the header columns will be matched and verified 
        header_set=set(header)
         
        #Guard 3 : Missing columns ( Priority 1 ) missing required columns ( works for any number of input columns) .. ex -["product_id","name","name","quantity",discount"]
        # Earlier this example returned "duplicate headers found" instead of our priority "missing price" , Using Guard Clause pattern + req_headers as Tuple helps prevent that Edge case.
       
        # Directly Related to 124-  Using req_headers as Tuple preserves the header order unlike using the Set which causes unpredicable behaviour due to random order of headers being checked in every run 
        
        # even ex-["product_id","name","name"] will return "missing quantity,price" instead of "duplicate headers found"
        
        # In case of SPACE CONTAINING INPUT ex - ["prod_id","name"," quantity","price "] , A missing error will be reported - missing quantity,price
        missing_headers=[col for col in req_headers if col not in header_set]
        if missing_headers:
            return None , f"missing {",".join(missing_headers)}"
         
        # Guard 4 ( Priority 2 ) : Duplicate columns 
        if len(header_set)!=len(header):
            return None , "duplicate headers found"

        #Guard 5 ( Priority 3 ) : Unexpected Columns 
        if not header_set.issubset(req_headers):
            return None , "Unexpected headers found"

        # Happy Path : All Guards passed 
        mapping = {name:index for index , name in enumerate(header)}
        return mapping , None 


def main():
    try:

       with open("input.csv","r",encoding = "utf-8-sig",newline="") as infile :
           reader=csv.reader(infile,strict=True) # strict = True done in order to raise the Malformed CSV input error 
           header =  next(reader,None)
    
        ##  header=[h.strip().lower() for h in header] #if header has surrounding spaces ex -(" name" or "price ") or uppercase letterse ex("Name")

           mapping , error_msg= validate_headers(header)
    
           if error_msg:
              print(error_msg)
              return 
    
           accepted_records,rejected_records=process_records(reader,mapping)

           if not accepted_records and not rejected_records: # the case where No data records are present , just the Header row present : Not an error according to the bussiness contract 
             print("No Data Records were found in the input file.")


           with open("cleaned.csv","w",encoding="utf-8",newline="") as outfile:
                writer=csv.DictWriter(outfile ,fieldnames=["product_id","name","quantity","price"],extrasaction="ignore")

                writer.writeheader()
                writer.writerows(accepted_records)

           with open("validation_report.txt","w",encoding ="utf-8") as outfile: # dont have to include "newline="" ".. thats limited to CSV files only 
               outfile.write("VALIDATION REPORT\n")
               outfile.write("\n")
               outfile.write("------------------------")
               outfile.write("\n")
               outfile.write("\n")
               outfile.write(f"Total accepted records : { len(accepted_records)}\n" )
               outfile.write("\n")
               outfile.write(f"Total rejected records : {len(rejected_records)}\n")
               outfile.write("\n")
               outfile.write("------------------------")
               outfile.write("\n")
               outfile.write("\n")
               outfile.write("REJECTED RECORD DETAILS\n")
               outfile.write("\n")


               if len(rejected_records)==0:
                  outfile.write("No data records found")
         

               for row in rejected_records:
         
                  outfile.write(f"Record {row['record_no']} :- \n")
                  outfile.write("\n")

                  for reason in row["rejection_reasons"]:
                         outfile.write(f"- {reason}\n")
                         
                  outfile.write("\n")
           print("Program ended successfully .. output files generated ")

    
    except FileNotFoundError : 
        print("Input file not found")
        return 
    except csv.Error as e:
        print(f"CSV parsing error : {e}")
        return 

if __name__=="__main__":
    main()








