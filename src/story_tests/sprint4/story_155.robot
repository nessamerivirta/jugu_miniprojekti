*** Settings ***
Resource         ../resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***

User can can add note
    Create Book  robotnote123  Test Author  Robot Test Book  2026  Test Publisher

    Fill Text  [name="txtnote"]  Tavallista tarinaa
    Click  [name="btnnote"]

    Close Browser
    Open And Configure Browser

    Go To  ${HOME_URL}/view_references

    Get Text  body  *=  robotnote123
    Get Text  [name="txtnote"]  ==  Tavallista tarinaa
