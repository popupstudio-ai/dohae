from rest_framework.exceptions import APIException

# from charamel.error_data import ErrorStatus

# class EmptyValueError(APIException):
#     status_obj = ErrorStatus['empty_value']
#     status_code = 400
#     default_detail = status_obj.err_name
#     default_code = status_obj.code

class ValidationError(APIException):
    # status_obj = ErrorStatus['empty_value']
    status_code = 400
    default_detail = 'Validation error occured'
    default_code = 'validation_error'