import csv 
import re 
from pathlib import Path
import argparse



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
            prod_name=prod_name.strip()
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

def parse_args(argv=None): # TEST CASES TO CHECK THE Input filename by User CLI features are given in concepts.txt 
                           # When argv =None , argparse reads command-line arguments IN TERMINAL from sys.argv
                           #When argv is a list , aragparse parse the arguments supplied in that list 

                           # SO NOW the applications supports 2 EXECUTION MODES:
                            
                           #                     1.) ACTUAL Terminal Execution   ---- Read automatically from sys.argv
                           #                     2.)Programmatic execution(tests) ----- pass an explicit list to main(argv)



    parser=argparse.ArgumentParser(description = "Validate and clean a CSV file")  #create the parser object 

    parser.add_argument("input_file",type=Path,help="Path to the input CSV file") # the registered required positional arguement is stored under "input_file" now ,
                                                                        # accessed using args.input_file being the variable that stores it so , 
                                                                        # args.input_file = "test_input.csv" - ( say user enters test_input.csv as the input file) , 
                                                                        # ,saved as a string when type=Path in is not written and other method is chosen ,
                                                                        # , currently saved as a Path object

                                                                        # help attribute documents what a person needs to type there...user accesses using python main.py --help

    return parser.parse_args(argv)  #parse the arguments and returns the Namespace object i.e bundles all final values into a container object ( usually saved as args)

# when we pass parse_args(["inventory.csv"]) - args.input_file contains inventory.csv as a pathlib object since we included type=Path
# when parse_args([]) passed , i.e an empty list , then argparse returns a "USAGE ERROR" to terminal , stops the program with SystemExit(2) as input_file is 
# a "Required Position Argument "   
# we can only pass a LIST or a TUPLE or a None ( if nothing is specified , this is used as a Default value , which makes it read the real terminal arguments 
# from sys.argv[1:])  , passing a String is not allowed since 
# string will be treated as a sequence of letters and so a List of individual Letters will be assumed --- logical ERROR 
#sys.argv is a List that stores every word typed in the terminal when we run a script and the first element in the list is the script file's name i.e main.py
# that's why to skip the name , we do sys.argv[1:] to only focus on arguments 

def main(argv=None): # argv=None is the default mode -- connect this to parse_args() intro commments 

    args=parse_args(argv)
    input_path=args.input_file

    if input_path.suffix.lower() !=".csv":   #this accepts ".csv", ".CSV",".CsV" etc but rejects any other ext. like ".txt",".json" etc
                                             # However a text file named as input.csv can also pass this test , acceptable for this project
        print(f"Error: Expected a .csv file, got '{input_path.suffix or 'no extension'}'.")
        return


    output_path = Path("cleaned.csv") #gets the complete path to cleaned.csv output file 

    if input_path.resolve() == output_path.resolve():    # handles the case when input file = cleaned.csv , which is accepted by above condition, and produces desired results
                                                         # However , it overwrites the original input file -- Data security issue, so user can't choose a filename same as
                                                         # the output files .
                                                         #if the path of both files , i.e the input file and output cleaned.csv file -Same so - Blocked  
                                                         #if the path is not same , or if cleaned.csv is located in some other folder and not in csv validator project,
                                                         # then its ALLOWED..since we're not modifying the project output file but some other file named as cleaned.csv
        print("Error: Input file cannot be same as the output file (cleaned.csv)")
        return

    # when the input file is actually a directory , execution only reaches here if the supplied name has ".csv" in the last.. else it'll be blocked 
    # by the above .csv if statement itself

    if input_path.is_dir():    # for the Case when a directory ending with ".csv" is passed instead of an actual .csv file
                               # On Windows, attempting to open a directory with open() raises PermissionError instead of IsADirectoryError , 
                               # However , IsADirectoryError except block is added as an additional safeguard 
                               # is_dir() is included in Path module
         print(f"Error: '{input_path}' is a directory, not a file.")
         return


    try:

       with open(input_path,"r",encoding = "utf-8-sig",newline="") as infile :   # changed the hardcoded "input.csv" to whatever the user inputs as filename 
           reader=csv.reader(infile,strict=True) # strict = True done in order to raise the Malformed CSV input error 
           header =  next(reader,None)
    
        ##  header=[h.strip().lower() for h in header] #if header has surrounding spaces ex -(" name" or "price ") or uppercase letterse ex("Name")

           mapping , error_msg= validate_headers(header)
    
           if error_msg:
              print(error_msg)
              return 
    
           accepted_records,rejected_records=process_records(reader,mapping)

           if not accepted_records and not rejected_records: # the case where No data records are present , just the Header row present : Not an error according to the bussiness contract 
             print("Input file contains no inventory records.")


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


               if len(rejected_records)==0 and len(accepted_records)==0:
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
    except PermissionError: #added for the case when the input file is unreadable , or open in say Excel , user lacks reads permission on the input csv or write permis to
                            # create cleaned.csv in the current folder 
        print(f"Error: Permission denied accessing '{input_path}' or writing output files. Make sure the file is not open in another program.")
        return 
    except IsADirectoryError:    #checks if the passed input entity is a folder .. so that the application terminates correctly 
        print(f"Error: '{input_path}' is a directory, not a file.")
        return
    except csv.Error as e:
        print(f"CSV parsing error : {e}")
        return 

if __name__=="__main__":
    main()








