# Component                                 what to verify 

# validate_records()	                   Field validation, normalization, malformed records, multiple errors

#process_records()	                       Correct classification and record numbering

#Header validation	                       Missing, duplicate, unexpected, and reordered headers

#Main workflow	                           Reading input and producing the correct output files

#Error handling	                           Missing input file, unreadable input, invalid headers

#Report generation	                       Correct counts and rejection reasons


import unittest
from main import validate_records,process_records,validate_headers
from pathlib import Path 
from main import parse_args


class TestValidateRecords(unittest.TestCase):
    

    # to test if the record is VALID 
    def test_valid_record(self):
        # Arrange: prepare the input
        row = ["P101", "Keyboard", "+005", "12.50"]

        mapping = {
            "product_id": 0,
            "name": 1,
            "quantity": 2,
            "price": 3
        }
        
        # Act: execute the function being tested
        processed_record, errors = validate_records(row, 1, mapping)

        # Assert: verify the expected results
        self.assertEqual(errors, [])

        self.assertEqual(processed_record["record_no"], 1)
        self.assertEqual(processed_record["product_id"], "P101")
        self.assertEqual(processed_record["name"], "Keyboard")
        self.assertEqual(processed_record["quantity"], "5")
        self.assertEqual(processed_record["price"], "12.50")
    

    # to test invalid quantity in the record 
    def test_valid_quantity(self):
        row = ["P101", "Keyboard", "-3", "12.50"]

        mapping = {
            "product_id": 0,
            "name": 1,
            "quantity": 2,
            "price": 3
        }
        
        # Act: execute the function being tested
        processed_record, errors = validate_records(row, 1, mapping)

        self.assertTrue(errors) #checks that Errors list is NOT EMPTY 
        self.assertIn("quantity","".join(errors).lower()) # checks that error message mentions Quantity 
    

    # to test multiple errors in the same record 
    def test_multiple_validation_errors(self):
        
        row = ["P101", "   ", "-3", "15.999"]
        
        mapping = {
        "product_id": 0,
        "name": 1,
        "quantity": 2,
        "price": 3
         }

        processed_record,errors=validate_records(row,1,mapping)
        
        self.assertEqual(len(errors),3)
        errors_msg="".join(errors).lower()

        self.assertIn("name",errors_msg)
        self.assertIn("quantity",errors_msg)
        self.assertIn("price",errors_msg)

    
    # to test Malformed Records i.e Wrong number of columns 
    def test_malformed_rows(self):
        row = ["P101", "Keyboard", "5"]

        mapping = {
        "product_id": 0,
        "name": 1,
        "quantity": 2,
        "price": 3
         }
        

        processed_record,errors=validate_records(row , 1, mapping)

        self.assertTrue(errors)
        self.assertIn("column","".join(errors).lower())
        self.assertEqual(processed_record["record_no"],1)


    # to test an Empty Row 
    def test_empty_rows(self):

        row = []


        mapping = {
        "product_id": 0,
        "name": 1,
        "quantity": 2,
        "price": 3
         }
        
        processed_records,errors=validate_records(row , 1 , mapping)

        self.assertTrue(errors)
        self.assertIn("row","".join(errors).lower())
        self.assertEqual(len(processed_records),2)
        self.assertEqual(processed_records["record_no"],1)

     
    # Tests for process_records() listed : 

    def test_classifies_each_row_correctly(self):

        rows = [
        ["P101", "Keyboard", "5", "12.50"],
        ["P102", "Mouse", "-3", "8.00"],
        ["P103", "Monitor", "2", "150.00"]
         ]

        mapping = {
        "product_id": 0,
        "name": 1,
        "quantity": 2,
        "price": 3
         }

        accepted_records , rejected_records=process_records(rows , mapping)

        self.assertEqual(len(accepted_records),2)
        self.assertEqual(len(rejected_records),1)

        self.assertEqual([record["record_no"] for record in accepted_records],[1,3])
        self.assertEqual([record["record_no"] for record in rejected_records],[2])


    # Tests for Header Validation: -


    #1.) Accepted headers validation 
    def test_validate_headers(self):

        header = ["price", "product_id", "quantity", "name"]
        expected_mapping = {
                  "price": 0,
                  "product_id": 1,
                  "quantity": 2,
                  "name": 3
                }  
        
        mapping , error_msg=validate_headers(header)
        self.assertEqual(mapping,expected_mapping)
        self.assertIsNone(error_msg)

    #2.) Missing headers validation:-
    
    def test_missing_headers(self):

        header=["product_id","name","quantity"]
        header1=["product_id","name","quantity","discount"]
        header2=["product_id","name","name"]    
        header3 =["product_id","name","name","discount"]

        # in all these cases , the priority is to identify the Missing Column instead of spotting any other issue even if the exist 

        mapping,error_msg=validate_headers(header)

        self.assertIsNone(mapping)
        self.assertIsNotNone(error_msg)
        self.assertEqual(error_msg,"missing price")

        mapping1,error_msg1=validate_headers(header1)

        self.assertIsNone(mapping1)
        self.assertIsNotNone(error_msg1)
        self.assertEqual(error_msg1,"missing price")

        mapping2,error_msg2=validate_headers(header2)

        self.assertIsNone(mapping2)
        self.assertIsNotNone(error_msg2)
        self.assertEqual(error_msg2,"missing quantity,price")

        mapping3,error_msg3=validate_headers(header3)

        self.assertIsNone(mapping3)
        self.assertIsNotNone(error_msg3)
        self.assertEqual(error_msg3,"missing quantity,price")


    #3.) Duplicate headers validation:-

    def test_duplicate_headers(self):

        header1=["product_id","name","price","quantity","name"]

        header2=["product_id","name","quantity","price","quantity"]

        mapping1,error_msg1=validate_headers(header1)

        self.assertIsNone(mapping1)
        self.assertIsNotNone(error_msg1)
        self.assertEqual(error_msg1,"duplicate headers found")
        
        mapping2,error_msg2=validate_headers(header2)
        self.assertIsNone(mapping2)
        self.assertIsNotNone(error_msg2)
        self.assertEqual(error_msg2,"duplicate headers found")


    #4.) Unexpected headers validation:-

    def test_unexpected_headers(self):
        header=["product_id","name","quantity","price","discount"]
        header1=["product_id","name","price","extra","quantity"]

        mapping,error_msg=validate_headers(header)

        self.assertIsNone(mapping)
        self.assertIsNotNone(error_msg)
        self.assertEqual(error_msg,"Unexpected headers found")

        mapping1,error_msg1=validate_headers(header1)

        self.assertIsNone(mapping1)
        self.assertIsNotNone(error_msg1)
        self.assertEqual(error_msg1,"Unexpected headers found")


    # 5.) Capitalized headers validation:-
    def test_capitalized_headers(self):

        header1 = ["Name", "quantity", "product_id", "price"]       # First letter capitalized
        header2 = ["name", "quantitY", "product_id", "price"]       # Last letter capitalized
        header3 = ["name", "quantity", "product_Id", "price"]       # Middle letter capitalized
        header4 = ["PRICE", "quantity", "product_id", "name"]       # One full header uppercase
        header5 = ["NAME", "QUANTITY", "PRODUCT_ID", "PRICE"]       # All headers uppercase

        mapping1, error_msg1 = validate_headers(header1)
        self.assertIsNone(mapping1)
        self.assertIsNotNone(error_msg1)
        self.assertEqual(error_msg1,"Headers must be all lowercase")

        mapping2, error_msg2 = validate_headers(header2)
        self.assertIsNone(mapping2)
        self.assertIsNotNone(error_msg2)
        self.assertEqual(error_msg2,"Headers must be all lowercase")

        mapping3, error_msg3 = validate_headers(header3)
        self.assertIsNone(mapping3)
        self.assertIsNotNone(error_msg3)
        self.assertEqual(error_msg3,"Headers must be all lowercase")

        mapping4, error_msg4 = validate_headers(header4)
        self.assertIsNone(mapping4)
        self.assertIsNotNone(error_msg4)
        self.assertEqual(error_msg4,"Headers must be all lowercase")

        mapping5, error_msg5 = validate_headers(header5)
        self.assertIsNone(mapping5)
        self.assertIsNotNone(error_msg5)
        self.assertEqual(error_msg5,"Headers must be all lowercase")
    

    # Testing empty data records ( Only the header row present )
    def test_empty_data_records(self):
        reader=[]
        mapping = {
        "product_id": 0,    
        "name": 1,
        "quantity": 2,
        "price": 3
         }

        accepted_records, rejected_records=process_records(reader,mapping)
        
        self.assertEqual(accepted_records,[])
        self.assertEqual(rejected_records,[])
        
class TestParseArgs(unittest.TestCase):

    # to test -parse_args() function -  When input filename given , it correctly parses the filename to a Path object 
    def test_parse_valid_filename(self):

        #verify 2 things : 1.) parsed filename equals Path("input.csv")
                          # 2.) parsed filename is an instance of Path 

        argv=["input.csv"]  # Arrange - Given Input filename 

        args=parse_args(argv)   # Act  input filename passed into target function
        
        # Asesrtions :- 

        self.assertEqual(args.input_file , Path("input.csv"))
        self.assertIsInstance(args.input_file ,Path)

    # Missing required filename Test 
    def test_missing_filename(self):

        with self.assertRaises(SystemExit) as context: #tells unittest : 1.) execute the code inside this block 
                                                                        #2.) expect a SystemExit exception
                                                                        #3.)if that exception occurs , capture it in context 
                                                                        #4.) if it deosn't occur, mark the test as FAILED 

            parse_args([])  # pass and test empty list as an argument 
        
        self.assertEqual(context.exception.code,2) # check if the function parse_args() exits with code 2 which is the standard error exit code
                                                   # used by argparse for invalid or missing arguments 









        
















if __name__ == "__main__":
    unittest.main()



 






