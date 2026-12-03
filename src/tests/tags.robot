*** Settings ***
Resource    resource.robot
Suite Setup     Open And Configure Browser
Suite Teardown  Close Browser
Test Setup      Reset Application And Go To Starting Page

*** Keywords ***
Set Reference Fields
    [Arguments]    ${title}    ${author}    ${year}
    Fill Text    input[name="title"]    ${title}
    Fill Text    input[name="author"]    ${author}
    Fill Text    input[name="year"]    ${year}

Set Tag
    [Arguments]    ${tag}
    Fill Text    input[name="tag"]    ${tag}


*** Test Cases ***
Create Reference With Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Set Tag    Python
    Click Create Reference
    Get Text    body    contains    Test Title
    Get Text    body    contains    Python

Create Reference Without Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Click Create Reference
    Get Text    body    contains    Test Title

Create Reference With Too Long Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    ${long_tag}=    Evaluate    "a" * 51
    Set Tag    ${long_tag}
    Click Create Reference
    Get Text    body    contains    Tag is too long

Create Reference With Whitespace Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Set Tag    ${SPACE * 3}
    Click Create Reference
    Get Text    body    contains    Test Title