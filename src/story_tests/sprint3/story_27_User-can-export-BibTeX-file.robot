*** Settings ***
Resource  ../resource.robot
Library   OperatingSystem

Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
User can export all references as BibTeX
    Create Book  Book2026  Brown  Test Book  2026  Publisher
    Create Article  Article2026  Smith  Test Article  2026  Journal  2  10--20
    Create Inproceeding  Conf2026  Jones  Test Conference  2026  Proceedings

    ${content}=  Download BibTeX

    Should Contain  ${content}  @book{Book2026,
    Should Contain  ${content}  @article{Article2026,
    Should Contain  ${content}  @inproceedings{Conf2026,

User can export filtered references
    Create Book  Book2026  Brown  Test Book  2026  Publisher
    Create Article  Article2026  Smith  Test Article  2026  Journal  2  10--20

    Click  id=btntoggle
    Check Checkbox  [name="cbtype"]
    Select Options By  id=seltype  value  book
    Click  id=btnupdate
    Get Text  id=reference-count  ==  1 item

    ${content}=  Download BibTeX

    Should Contain  ${content}  @book{Book2026,
    Should Not Contain  ${content}  Article2026

User can export searched references
    Create Book  Book2026  Brown  Test Book  2026  Publisher
    Create Article  Article2026  Smith  Test Article  2026  Journal  2  10--20

    Fill Text  id=reference-search  Brown
    Get Text  id=reference-count  ==  1 item
    ${states}=  Get Element States  [data-reference-card] >> nth=1
    Should Not Contain  ${states}  visible

    ${content}=  Download BibTeX

    Should Contain  ${content}  @book{Book2026,
    Should Not Contain  ${content}  Article2026

Export is empty when no references match
    Create Book  Book2026  Brown  Test Book  2026  Publisher

    Fill Text  id=reference-search  Unknown
    Get Text  id=reference-count  ==  0 items

    ${content}=  Download BibTeX

    Should Be Empty  ${content}

*** Keywords ***
Download BibTeX
    ${promise}=  Promise To Wait For Download
    Click  id=export-bibtex
    ${download}=  Wait For  ${promise}
    ${content}=  Get File  ${download}[saveAs]
    RETURN  ${content}