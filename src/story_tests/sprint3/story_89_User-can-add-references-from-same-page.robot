*** Settings ***
Resource         ../resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
After adding a book there is one book on the list
    Create Book  TestAddBook  Tester  Add book  2026  Jess
    Get Text  body  *=  1 item

After adding a book its information is displayed
    Create Book  TestDisplayInformation  Tester  Add book  2026  Jess
    Get Text  body  *=  TestDisplayInformation
    Get Text  body  *=  Tester
    Get Text  body  *=  Add book

    # EMK did not find the button with swift browsing
    # Get Text  body  *=  2026

After adding two books there are two references
    Create Book  TestTwoBooks  Tester  First book  2026  Jess
    Create Book  Test2  Tester2  Second book  2025  Jess
    Get Text    body    *=  2 items

Add new reference link opens the correct page
    Go To    ${HOME_URL}
    Click    text=Add new reference
    Get Url    ==    ${HOME_URL}/new_reference
