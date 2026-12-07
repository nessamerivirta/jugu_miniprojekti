*** Settings ***
Resource         ../resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Publishing year must contain up to four digits
    Go To  ${HOME_URL}/new_reference
    Get Attribute  [name="publishing_year"]  pattern  ==  [0-9]{1,4}
    Get Attribute  [name="publishing_year"]  maxlength  ==  4

    Fill Text  [name="publishing_year"]  20a4
    ${is_valid}=  Evaluate JavaScript  ${None}  () => document.querySelector('[name="publishing_year"]').checkValidity()
    Should Be Equal  ${is_valid}  ${False}

    Fill Text  [name="publishing_year"]  2026
    ${is_valid}=  Evaluate JavaScript  ${None}  () => document.querySelector('[name="publishing_year"]').checkValidity()
    Should Be Equal  ${is_valid}  ${True}
