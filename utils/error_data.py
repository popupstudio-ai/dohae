from enum import Enum


class ErrorStatus(Enum):
	# not_http_exception = ('1000', 'not_http_exception')
	already_exist = ('1001', 'already_exist')	
	not_match = ('1002', 'not_match')
	not_exist = ('1003', 'not_exist')
	empty_value = ('1004', 'empty_value')
	max_length_exceed = ('1005', 'max_length_exceed')
	min_length_not_met = ('1006', 'min_length_not_met')
	time_limit_exceed = ('1007', 'time_limit_exceed')
	pair_not_match = ('1008', 'pair_not_match')
	check_needed = ('1009', 'check_needed')
	condition_not_met = ('1010', 'condition_not_met') 
	wrong_password = ('1011', 'wrong_password')
	incorrect_request_data =  ('1012', 'incorrect_request_data')
	value_must_be_empty = ('1013', 'value_must_be_empty')
	empty_query = ('1014', 'empty_query')
	permission_denied = ('0403', 'permission_denied')
	not_found = ('0404', 'not_found')

	# not_authorized = ('2001', 'not_authorized')

	def __new__(cls, err_code, err_name):
		# create a new instance of cls
		member = object.__new__(cls)

		# set up instance attributes
		member._value_ = err_code
		member.err_name = err_name
		return member
	
	@property
	def code(self):
		return self.value