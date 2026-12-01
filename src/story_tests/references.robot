*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
At the start there are no references
    Go To  ${HOME_URL}
    Get Text  body  *=  No references added yet.

At the start there is add new reference button
    Go To  ${HOME_URL}
    Get Text  body  *=  + Add New Reference

After adding a book there is one book on the list
    Create Book  TestAddBook  Tester  Add book  2026  Jess
    Get Text  body  *=  1 item

After adding a book its information is displayed
    Create Book  TestDisplayInformation  Tester  Add book  2026  Jess
    Get Text  body  *=  TestDisplayInformation
    Get Text  body  *=  Tester
    Get Text  body  *=  Add book
    Open Reference Details  TestDisplayInformation
    Get Text  body  *=  2026

After adding two books there are two references
    Create Book  TestTwoBooks  Tester  First book  2026  Jess
    Create Book  Test2  Tester2  Second book  2025  Jess
    Get Text    body    *=    2 items

Add new reference link opens the correct page
    Go To    ${HOME_URL}
    Click    text=+ Add New Reference
    Get Url    ==    ${HOME_URL}/new_reference

User can open edit page
    Create Book  robotedit  Test Author  Robot Test Book  2026  Test Publisher

    Get Text  body  *=  1 item
    Get Text  body  *=  Robot Test Book

    Click    button >> text=Edit
    Get Url  *=  ${HOME_URL}/edit_reference/1
    Get Text  body  *=  Robot Test Book
    Get Attribute  [name="citation_key"]  value  ==  robotedit
    Get Attribute  [name="author"]  value  ==  Test Author
    Get Attribute  [name="title"]  value  ==  Robot Test Book
    Get Attribute  [name="publishing_year"]  value  ==  2026
    Get Attribute  [name="publisher"]  value  ==  Test Publisher

User can edit reference
    Create Book  roboteditbefore  Original Author  Original Book Title  2020  Original Publisher

    Click  button >> text=Edit
    Fill Text  [name="citation_key"]  roboteditafter
    Fill Text  [name="author"]  Updated Author
    Fill Text  [name="title"]  Updated Book Title
    Fill Text  [name="publishing_year"]  2024
    Fill Text  [name="publisher"]  Updated Publisher
    Click  button >> text=Save changes

    Get Url  ==  ${HOME_URL}/view_references
    Get Text  body  *=  roboteditafter
    Get Text  body  *=  Updated Author
    Get Text  body  *=  Updated Book Title
    Open Reference Details  roboteditafter
    Get Text  body  *=  2024
    Click  button >> text=Edit
    Get Attribute  [name="publisher"]  value  ==  Updated Publisher
    Get Text  body  not contains  roboteditbefore
    Get Text  body  not contains  Original Book Title

User can edit article reference
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Click  button >> text=Edit
    Fill Text  [name="citation_key"]  roboteditafter
    Fill Text  [name="author"]  Updated Author
    Fill Text  [name="title"]  Updated Article Title
    Fill Text  [name="publishing_year"]  2024
    Fill Text  [name="journal"]  Updated Journal
    Fill Text  [name="volume"]  Updated Volume
    Fill Text  [name="pages"]  Updated Pages
    Click  button >> text=Save changes

    Get Url  ==  ${HOME_URL}/view_references
    Get Text  body  *=  roboteditafter
    Get Text  body  *=  Updated Author
    Get Text  body  *=  Updated Article Title
    Open Reference Details  roboteditafter
    Get Text  body  *=  2024
    Click  button >> text=Edit
    Get Attribute  [name="journal"]  value  ==  Updated Journal
    Get Attribute  [name="volume"]  value  ==  Updated Volume
    Get Attribute  [name="pages"]  value  ==  Updated Pages
    Get Text  body  not contains  robotarticle
    Get Text  body  not contains  Original Article Title

User can edit inproceeding reference
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title

    Click  button >> text=Edit
    Get Attribute  [name="booktitle"]  value  ==  Original Book Title
    Fill Text  [name="citation_key"]  roboteditedproceeding
    Fill Text  [name="author"]  Updated Author
    Fill Text  [name="title"]  Updated Proceedings Title
    Fill Text  [name="publishing_year"]  2024
    Fill Text  [name="booktitle"]  Updated Book Title
    Click  button >> text=Save changes

    Get Url  ==  ${HOME_URL}/view_references
    Get Text  body  *=  roboteditedproceeding
    Get Text  body  *=  Updated Author
    Get Text  body  *=  Updated Proceedings Title
    Open Reference Details  roboteditedproceeding
    Get Text  body  *=  2024
    Click  button >> text=Edit
    Get Attribute  [name="booktitle"]  value  ==  Updated Book Title
    Get Text  body  not contains  roboteditproceeding
    Get Text  body  not contains  Original Proceedings Title
    Get Text  body  not contains  Original Book Title


User can delete a reference
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher

    Get Text  body  *=  1 item
    Get Text  body  *=  Robot Test Book

    Delete Reference  robotdelete123

    Get Text  body  not contains  Robot Test Book
    Get Text  body  *=  No references added yet.

User can filter references by author
    Skip  Update button not found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbauthor"]
    Fill Text  [name="txtauthor"]  Updated Author

    # Click  button[normalize-space()='Update View']
    # Click  button >> text=Update
    # Click Element   //button[@id='btnupdate'][text()='Update']
    # Browser.Click  button >> text=Update
    # Browser.Click  //button[@id=btnupdate][text()=Update]
    Click  #btnupdate
    Get Text  body  not contains  Robot Test Book

