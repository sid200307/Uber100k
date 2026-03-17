from pydantic import BaseModel, field_validator
from typing import Optional


class Restaurant(BaseModel):

    Restaurant_Name:  str
    Res_Id:Optional[str]=None
    Phone_No: Optional[str]= None
    Full_Address: Optional[str]=None
    Street_address: Optional[str]=None
    City:Optional[str]=None
    Country:Optional[str]=None
    Region: Optional[str]= None
    Pincode:Optional[str]= None
    Timing:Optional[str]  = None
    ETA:Optional[str]  = None
    Map:Optional[str]  = None
    Dining_Modes:str    # always json.dumps → always str
    Cuisions:str
    Category:str
    Currency:Optional[str]=None


    @field_validator("Pincode", mode="before")
    @classmethod
    def clean_pincode(cls, v):
        if v is None or v == "None":
            return None
        return str(v)