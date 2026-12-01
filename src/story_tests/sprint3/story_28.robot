*** Settings ***
Resource         ../resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
User can filter references by author and none refs found
    # Skip  Update button not found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbauthor"]
    Fill Text  [name="txtauthor"]  Updated Author

    # These not working
    # Click  button[normalize-space()='Update View']
    # Click  button >> text=Update
    # Click Element   //button[@id='btnupdate'][text()='Update']
    # Browser.Click  button >> text=Update
    # Browser.Click  //button[@id=btnupdate][text()=Update]
    # Browser.Click  Element  //*[contains(text(), "Update")]
    # Browser.Click  Element  #btnupdate

    # Works OK
    Click  [name=btnupdate]
    # Works OK
    # Browser.Click  [name=btnupdate]

    Get Text  body  not contains  Robot Test Book
    Get Text  body  *=  No references added yet

User can filter references by author and two refs found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbauthor"]
    Fill Text  [name="txtauthor"]  Test Author

    Click  [name=btnupdate]

    Get Text  body  *=  Robot Test Book
    Get Text  body  *=  Original Article Title
    Get Text  body  *=  Number of references: 2

User can filter references by title and one ref found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbtitle"]
    Fill Text  [name="txttitle"]  Original Proceedings Title

    Click  [name=btnupdate]

    Get Text  body  not contains  Robot Test Book
    Get Text  body  *=  Original Author
    Get Text  body  *=  Number of references: 1

User can filter references by type book and one ref found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbtype"]

    Select Options By  [name="seltype"]  value  book

    Click  [name=btnupdate]

    Get Text  body  *=  Robot Test Book
    Get Text  body  *=  Number of references: 1

User can filter references by type inproceeding and one ref found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages

    Get Text  body  *=  Number of references: 3
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbtype"]

    Select Options By  [name="seltype"]  value  inproceeding

    Click  [name=btnupdate]

    Get Text  body  *=  Original Proceedings Title
    Get Text  body  *=  Number of references: 1

User can filter references by type article and two refs found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2026  Original Journal  Original Volume  Original Pages
    Create Book  robotdelete124  Test Author2  Robot Test Book2  2026  Test Publisher2
    Create Inproceeding  robotedit2proceeding  Original Author2  Original Proceedings Title2  2020  Original Book Title
    Create Article  robotarticle2  Test Author  Original Article2 Title  2026  Original Journal2  Original Volume  Original Pages2

    Get Text  body  *=  Number of references: 6
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbtype"]

    Select Options By  [name="seltype"]  value  article

    Click  [name=btnupdate]

    Get Text  body  *=  Original Article Title
    Get Text  body  *=  Original Article2 Title
    Get Text  body  *=  Number of references: 2

User can filter references by year and two refs found
    Create Book  robotdelete123  Test Author  Robot Test Book  2026  Test Publisher
    Create Inproceeding  roboteditproceeding  Original Author  Original Proceedings Title  2020  Original Book Title
    Create Article  robotarticle  Test Author  Original Article Title  2020  Original Journal  Original Volume  Original Pages
    Create Book  robotdelete124  Test Author2  Robot Test Book2  2026  Test Publisher2
    Create Inproceeding  robotedit2proceeding  Original Author2  Original Proceedings2 Title  2026  Original Book Title
    Create Article  robotarticle2  Test Author  Original Article2 Title  2026  Original Journal2  Original Volume  Original Pages2

    Get Text  body  *=  Number of references: 6
    Get Text  body  *=  Robot Test Book

    (Un)Check Checkbox  [name="cbpub_year"]

    Fill Text  [name="txtpub_year"]  2020

    Click  [name=btnupdate]

    Get Text  body  *=  Original Proceedings Title
    Get Text  body  *=  Original Article Title
    Get Text  body  *=  Number of references: 2
