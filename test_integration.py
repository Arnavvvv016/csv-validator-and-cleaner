#we don't want our tests repeatedly overwriting your actual project files.

#Using python's standard library provides tempfile.TemporaryDirectory() for this.

#It creates a temporary folder that we can use as an isolated test environment.
#We can place test input files there, run main() from that directory, inspect the generated outputs,
# and let Python clean up the temporary folder afterward.

import os
import tempfile 
import shutil
import unittest 
import csv
import io
from unittest.mock import patch
from contextlib import redirect_stdout 
from io import StringIO
from main import main

class TestIntegrationWorkflow(unittest.TestCase):

    def test_successful_output_generation(self): # Successful Output Generation Integration Test 

        # This test verifies:-

        #1. Both output files are created.
        #2. cleaned.csv contains exactly two accepted records.
        #3. Its columns appear in canonical order, regardless of the input column order.
        #4. The rejected record does not appear in cleaned.csv.
        #5. validation_report.txt reports two accepted and one rejected record.
        #6. The report identifies the rejected record and its reason.


        original_dir=os.getcwd()  #saving the current working directory so we can restore it after the test 
        source_file=os.path.abspath("input2.csv") # get full path before changing the directories 
        
        
        with tempfile.TemporaryDirectory() as temp_dir: #create an isolated directory that cleans itself up automatically 

            try: 

                shutil.copy(source_file,os.path.join(temp_dir,"input.csv")) #copy input2.csv into temp_dir as "input.csv"

                os.chdir(temp_dir)  # Switch the CURRENT WORKING DIRECTORY of the script to the speicified Temp Directory 
                
                main()  # Run the full workflow 
                 
                # Assert : Verify both output files were created 

                self.assertTrue(os.path.exists("cleaned.csv"),"cleaned.csv was not created")
                self.assertTrue(os.path.exists("validation_report.txt"),"validation_report.txt was not created")
                

                with open("cleaned.csv","r",encoding="utf-8",newline="") as f:
                    rows=list(csv.reader(f))



                self.assertEqual(rows[0],["product_id","name","quantity","price"])
                data_rows = rows[1:]
                self.assertEqual(len(data_rows),2)


                self.assertEqual(data_rows[0],["P101","Keyboard","10","12.50"])
                self.assertEqual(data_rows[1],["P102","Mouse","5","0.99"])

            
                with open("validation_report.txt","r",encoding="utf-8") as f:

                    report_text=f.read() #f.read() object returns the ENTIRE FILE CONTENTS AS A SINGLE STRING
                    #f.readlines() returns a LIST OF STRINGS 
                    #for line in f:  reads ONE LINE AT A TIME ,not loading the entire file into the memory like csv.reader() does 
                     

                    self.assertIn("Total accepted records : 2",report_text)
                    self.assertIn("Total rejected records : 1",report_text)

                    self.assertIn("Record 2 :- ",report_text)

                    self.assertIn("- Underscores not allowed in Quantity",report_text)
                    self.assertIn("- price value is Invalid",report_text)
                
               
            finally:
                
                   os.chdir(original_dir) # Switch back to the original folder before TemporaryDirectory deleted temp_dir , Hence "finally" is used
   


    def test_successful_empty_DataRecords_execution(self): #only header row present
      
      #  a CSV with valid headers and no data records is a successful input, not a failure.


                   # Verification	                              Expected result
                   
                   #Application execution	                    Completes successfully

                   #Console	                                    No data records found

                   #cleaned.csv	                              Contains canonical header only

                   #Accepted count	                                      0

                   #Rejected count	                                      0

                   #Rejection details	                         No rejected records

        original_dir = os.getcwd()

        with tempfile.TemporaryDirectory() as temp_dir:

            try:
                os.chdir(temp_dir)

                with open("input.csv","w",encoding="utf-8",newline="") as f: #creating the Only - Header row input file 
                    f.write("price,product_id,name,quantity\n")


                with patch("sys.stdout",new=io.StringIO()) as fake_out: # Runs main() while capturing console output via sys.stdout
                    main()
                    console_output=fake_out.getvalue()

                self.assertIn("Input file contains no inventory records.\nProgram ended successfully .. output files generated \n",console_output)

                with open("cleaned.csv","r",encoding="utf-8") as f:
                    rows= list(csv.reader(f))

                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0],["product_id","name","quantity","price"])
                

                with open("validation_report.txt","r",encoding="utf-8") as f:
                    report_text=f.read()

                    self.assertIn("Total accepted records : 0",report_text)
                    self.assertIn("Total rejected records : 0",report_text)

                    self.assertIn("No data records found",report_text)
            
            finally:
                os.chdir(original_dir)
            
            #sys.stdout stores/catches everything that's passed to print() in main()

            #io.StringIO() creates in memory text buffer which stores everything that main() prints inside "with block"

            #fake_out.getvalue() returns all printed text as a - regular string 



   # File Level "FAILURE TEST" 
    def test_missing_input_file_preserves_existing_input(self):
        
        #2. Create the two sentinel output files inside the temporary directory.
        #3. Capture standard output.
        #4. Call main().
        #5. Assert that the error message identifies the missing input file.
        #6. Read both output files and assert that their contents are unchanged.


        # MAIN GOAL - the Input file doesn't exist 
        #           - main() attempts to open the input.csv , FileNotFoundError is raised 
        #           - main() catches the exception
        #           - application prints a clear error message instead of a TRACEBACK 
        #           - redirect_stdout() to capture and VERIFY the error message occurs using the assertion 
        
        # NOT THE GOAL - to capture the FileNotFoundError exception 
        

        # Why redirect_stdout() - normally , print() sends its output to console using python's standard output stream - sys.stdout
        #                       - while writing automated tests, we sometimes want to capture that printed output and inspect it , 
        #                       - than simply displaying it in the console , the function helps in this 

        
        original_dir=os.getcwd()
       
        with tempfile.TemporaryDirectory() as temp_dir:

            try:
               
                os.chdir(temp_dir)
                
                # 1.) creating the sentinel output files :-

                with open("cleaned.csv","w",encoding="utf-8",newline="") as f:
                   f.write("OLD CLEANED DATA")                 #to verify if the existent file contents are preserved 

                with open("validation_report.txt","w",encoding="utf-8") as f:
                    f.write("OLD REPORT DATA")
                
                # 2.) capturing the output :-    (also explains the working of redirect_stdout() function )
               
                captured_output=StringIO()    # StringIO() creates an in-memory text stream/buffer , captured_output holds the captured console output 
                with redirect_stdout(captured_output):   # Temporarily REDIRECTS the standard output 
                    main()                               # executes while that redirection is ACTIVE 
                output = captured_output.getvalue()      #getvalue() retrieves the captured error message , output is a Normal Python String ,
                                                         # that we can inspect using assertions 
                
                # POINT note - redirect_stdout() doesn't catch Exceptions like FileNotFoundError , captures ONLY the PRINTED OUTPUT 

                
                #3.) Assertions:-

                self.assertIn("Input file not found",output) #matching the console output error message 
        
                with open("cleaned.csv",encoding="utf-8", newline="") as f:
                    content=f.read()
                
                with open("validation_report.txt",encoding="utf-8") as f:
                    report_text=f.read()

            
                self.assertIn("OLD CLEANED DATA",content)
                self.assertIn("OLD REPORT DATA",report_text)

                 
                
            finally:
                os.chdir(original_dir)
    

    # Input level "failure test"
    def test_invalid_headers_preserve_existing_outputs(self): 

        # to test that  " main() behaves correctly " when invalid headers are encountered 
        # the validate_headers() function already has unit tests for header validation cases , so we don't need to duplicate every case in integration testing 


        original_dir=os.getcwd()

        with tempfile.TemporaryDirectory() as temp_dir:

            try:
                os.chdir(temp_dir)

                with open("input.csv","w",encoding="utf-8",newline="") as f:  # preparing the test input.csv file with invalid headers: missing price
                    f.write("product_id,name,quantity\n")
                    f.write("P101,Keyboard,5")

                with open("cleaned.csv","w",encoding="utf-8",newline="") as f:  # sentinel output file 1
                    f.write("OLD CLEANED DATA")

                with open("validation_report.txt","w",encoding="utf-8") as f:  # sentinel output file 2 

                    f.write("OLD REPORT DATA")

                # capturing the console output error message - " missing price "
                captured_output=StringIO()
                with redirect_stdout(captured_output):
                    main()

                output=captured_output.getvalue()

                self.assertIn("missing price",output) #matching the console output error message 
   
                #verification of the unchanged output files 
                with open("cleaned.csv",encoding="utf-8") as f:
                     content=f.read()

                with open("validation_report.txt",encoding="utf-8") as f:
                    report_text=f.read()

                self.assertIn("OLD CLEANED DATA",content)
                self.assertIn("OLD REPORT DATA",report_text)

                
            
            finally:

                os.chdir(original_dir)


            # with this , 2 things verified : 
#                                  -  A MISSING INPUT FILE does not oevrwrite existing outputs 
#                                  -  INVALID HEADERS don't overwrite existing outputs 

    
    # Malformed CSV input test 
    def test_malformed_csv_format_preserves_existing_outputs(self):
        #1. Create an input CSV containing an unterminated quoted field.
        #2. Create existing cleaned.csv and validation_report.txt files containing sentinel content.
        #3. Run main() and capture its printed error message.
        #4. Verify that both existing output files remain unchanged.
          
         original_dir=os.getcwd()

         with tempfile.TemporaryDirectory() as temp_dir:

            try:
                 
                 os.chdir(temp_dir)

                 with open("input.csv","w",encoding="utf-8",newline="") as f:
                    f.write("product_id,name,quantity,price\n")
                    f.write("P101,Keyboard,5,12.50\n")
                    f.write("P102,\"Mouse,10,15.00\n")
                    f.write("P103,Monitor,2,250.00")    

                 with open("cleaned.csv","w",encoding="utf-8",newline="") as f:
                    f.write("OLD CLEANED DATA")

                 with open("validation_report.txt","w",encoding="utf-8",newline="") as f:
                    f.write("OLD REPORT DATA")
                 
                 captured_output=StringIO()
                 with redirect_stdout(captured_output):
                    main()

                 output = captured_output.getvalue()
                 
                 self.assertEqual("CSV parsing error : unexpected end of data",output.strip()) #strip() COMPULSORY since print() inserts a newline(\n) after each statement ,
                                                                                               # so captured_output.getvalue() contains newline at the end

                 with open("cleaned.csv",encoding="utf-8") as f:
                    content=f.read()
                 with open("validation_report.txt",encoding="utf-8") as f:
                    report_text=f.read()
                 
                 self.assertIn("OLD CLEANED DATA",content)
                 self.assertIn("OLD REPORT DATA",report_text)

            finally:
                os.chdir(original_dir)

                 
       