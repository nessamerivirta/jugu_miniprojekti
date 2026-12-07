*** Settings ***
Resource  ../resource.robot

Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
User can view BibTeX of a reference
    Create Book  Book2026  Brown  Test Book  2026  Publisher
    Open Reference Details  Book2026

    Get Text  css=.bibtex-code  contains  @book{Book2026,

User can copy BibTeX of a reference
    Create Book  Book2026  Brown  Test Book  2026  Publisher
    Open Reference Details  Book2026

    Click  css=.copy-bibtex
    Get Text  css=.copy-bibtex  ==  Copied!