*** Settings ***
Resource         ../resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
User can add a sticker to a new reference
    Open And Fill Reference Form  book  robotsticker  Test Author  Sticker Test Book  2026
    Fill Text  [name="publisher"]  Test Publisher
    Click  css=#open-sticker-picker
    Click  //label[contains(@class, 'sticker-selection-option')][.//input[@value='stickers/coffee.png']]
    Click  button >> text=Create

    Get Attribute  //article[.//div[contains(@class, 'cit-key') and contains(normalize-space(), 'robotsticker')]]//img  src  ==  /static/stickers/coffee.png

User can change a reference sticker
    Create Book  robotstickeredit  Test Author  Sticker Edit Book  2026  Test Publisher
    Click  button >> text=Edit
    Click  css=#open-sticker-picker
    Click  //label[contains(@class, 'sticker-selection-option')][.//input[@value='stickers/panda.png']]
    Click  button >> text=Save changes

    Get Attribute  //article[.//div[contains(@class, 'cit-key') and contains(normalize-space(), 'robotstickeredit')]]//img  src  ==  /static/stickers/panda.png
