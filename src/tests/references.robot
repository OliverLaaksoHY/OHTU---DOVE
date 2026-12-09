*** Settings ***
Resource  resource.robot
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
    Fill Text    input[name="tags"]    ${tag}

*** Test Cases ***
Open Add Reference Page
    Click  .dove-actions >> text=Add reference
    Add Reference Page Should Be Open

Search DOI Dialog Submits Identifier
    Go To Add Reference Page
    Click    id=search-doi-button
    Wait For Elements State    id=doi-search-dialog    visible
    Fill Text    id=doi-input    not-a-doi
    Click    css=#doi-search-dialog button[type="submit"]
    Get Text    css=.info    ==    Enter a valid DOI identifier.

Open File Menu From Library And Reference Details
    Create Reference    Dune    Frank Herbert    1965
    Go To    ${HOME_URL}
    Click    text=File
    Click    id=file-menu >> text=Add Reference
    Add Reference Page Should Be Open
    Click    text=File
    Click    id=file-menu >> text=Reference Library
    Click    text=Dune
    Click    text=File
    Click    id=file-menu >> text=Reference Library
    Home Page Should Be Open

Create Reference
    Go To Add Reference Page
    Set Reference Title  The Hobbit
    Set Reference Author  J. R. R. Tolkien
    Set Reference Year  1937
    Click Create Reference
    Home Page Should Be Open
    Reference Should Be Visible  The Hobbit  J. R. R. Tolkien  1937

Open Reference Details
    Create Reference  The Hobbit  J. R. R. Tolkien  1937
    Go To  ${HOME_URL}
    Click  text=The Hobbit
    Get Text  body  *=  The Hobbit
    Get Text  body  *=  Author: J. R. R. Tolkien
    Get Text  body  *=  Year: 1937

Reject Invalid Year
    Go To Add Reference Page
    Set Reference Title  The Hobbit
    Set Reference Author  J. R. R. Tolkien
    Set Reference Year  937
    Click Create Reference
    Add Reference Page Should Be Open
    Get Text  body  *=  Year must be an integer between 1000 and 2999

Edit Reference Saves Changes To The Selected Book
    Create Reference    Dune    Frank Herbert    1965
    Create Reference    The Hobit    J. Tolkien    1936
    Go To    ${HOME_URL}
    Click    text=The Hobit
    ${book_url}=    Get Url
    Click    css=.dove-toolbar a[aria-label="Edit reference"]
    Get Property    id=title    value    ==    The Hobit
    Get Property    id=author    value    ==    J. Tolkien
    Get Property    id=year    value    ==    1936

    Set Reference Title    The Hobbit
    Set Reference Author    J. R. R. Tolkien
    Set Reference Year    1937
    Click    input[value="Update reference"]
    Home Page Should Be Open
    Get Element Count    css=tbody a[href^="/reference/"]    ==    2

    Click    text=The Hobbit
    Get Url    ==    ${book_url}
    Reload
    Reference Should Be Visible    The Hobbit    J. R. R. Tolkien    1937
    Go To    ${HOME_URL}
    Click    text=Dune
    Reference Should Be Visible    Dune    Frank Herbert    1965

Edit Reference Rejects Blank Author
    Create Reference    Dune    Frank Herbert    1965
    Go To    ${HOME_URL}
    Click    text=Dune
    ${book_url}=    Get Url
    Click    css=.dove-toolbar a[aria-label="Edit reference"]
    Set Reference Title    Changed title
    Set Reference Author    ${SPACE}
    Click    input[value="Update reference"]
    Get Text    css=.info    ==    author must be at least 1 letter

    Go To    ${book_url}
    Reference Should Be Visible    Dune    Frank Herbert    1965

Remove Reference
    Create Reference    Dune    Frank Herbert    1965
    Go To    ${HOME_URL}
    Click    text=Dune
    Click    css=.dove-toolbar a[aria-label="Delete"]
    Get Title    ==    Delete Reference
    Get Text    body    *=    Are you sure you want to delete this reference?
    Click    input[name="delete"]
    Home Page Should Be Open
    Get Element Count    css=tbody a[href^="/reference/"]    ==    0
    Get Text    body    *=    No saved references.

View BibTeX Entry
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Go To    ${HOME_URL}
    Click    text=The Hobbit
    Click    css=.dove-toolbar a[aria-label="View BibTeX"]
    Get Text    pre    *=    @book{tolkien1937
    Get Text    pre    *=    title = {The Hobbit}
    Get Text    pre    *=    author = {J. R. R. Tolkien}
    Get Text    pre    *=    year = {1937}

BibTeX Page For Missing Reference Shows Not Found
    Go To    ${HOME_URL}/bibtex/999999
    Get Text    body    *=    Reference not found

Filter References By Year Range
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Create Reference    Dune    Frank Herbert    1965
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text="Filter"
    Fill Text    iframe[name="dove-content"] >>> id=from-year    1937
    Fill Text    iframe[name="dove-content"] >>> id=to-year    1937
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    1
    Get Text    iframe[name="dove-content"] >>> css=tbody    *=    The Hobbit

Clear Reference Filters
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Create Reference    Dune    Frank Herbert    1965
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text="Filter"
    Fill Text    iframe[name="dove-content"] >>> id=from-year    1950
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    1
    Click    iframe[name="dove-content"] >>> text="Filter"
    Click    iframe[name="dove-content"] >>> text=Clear filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    2

Filter References By Tag
    Create Reference    Dune    Frank Herbert    1965    science-fiction
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text="Filter"
    Get Element Count    iframe[name="dove-content"] >>> css=input[name="tags"][value="science-fiction"]    ==    1
    Check Checkbox    iframe[name="dove-content"] >>> css=input[name="tags"][value="science-fiction"]
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    1
    Get Text    iframe[name="dove-content"] >>> css=tbody    *=    Dune

Copy Bibtex For Filtered References
    Create Reference    Dune    Frank Herbert    1965    science-fiction
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text="Filter"
    Check Checkbox    iframe[name="dove-content"] >>> css=input[name="tags"][value="science-fiction"]
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=button.copy-bibtex    ==    1
    ${bibtex}=    Evaluate JavaScript    iframe[name="dove-content"] >>> id=bibtex-export    (element) => element.value
    Should Contain    ${bibtex}    @book{herbert1965
    Should Not Contain    ${bibtex}    tolkien1937

Filter References By Tag Across Reference Types
    Create Reference    Dune    Frank Herbert    1965    shared-tag
    Go To Add Reference Page
    Select Reference Type    article
    Set Reference Title    An Article Study
    Set Reference Author    Jane Doe
    Set Reference Journal    A Journal
    Set Reference Volume    5
    Set Reference Pages    10--20
    Set Reference Year    2020
    Set Tag    shared-tag, article-only
    Click Create Reference
    Go To Add Reference Page
    Select Reference Type    inproceeding
    Set Reference Title    A Paper
    Set Reference Author    Jane Doe
    Set Reference Book Title    Proceedings
    Set Reference Pages    1--9
    Set Reference Year    2021
    Set Tag    shared-tag, proceedings-only
    Click Create Reference
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text="Filter"
    Check Checkbox    iframe[name="dove-content"] >>> css=input[name="tags"][value="shared-tag"]
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    3

Edit Article Tags
    Go To Add Reference Page
    Select Reference Type    article
    Set Reference Fields    Tagged Article    Jane Doe    2020
    Set Reference Journal    A Journal
    Set Reference Volume    5
    Set Reference Pages    1--5
    Set Tag    original
    Click Create Reference
    Go To    ${HOME_URL}
    Click    text=Tagged Article
    Click    css=.dove-toolbar a[aria-label="Edit reference"]
    Get Property    id=tags    value    ==    original
    Set Tag    updated, shared
    Click    input[value="Update reference"]
    Go To    ${HOME_URL}
    Click    text=Tagged Article
    Get Text    body    *=    Tag: shared, updated

Create Reference With Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Set Tag    Python, programming
    Click Create Reference
    Get Text    body    contains    Test Title
    Get Text    body    contains    Python, programming

Create Reference Without Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Click Create Reference
    Get Text    body    contains    Test Title

Create Reference With Whitespace Tag
    Go To Add Reference Page
    Set Reference Fields    Test Title    Test Author    2023
    Set Tag    ${SPACE * 3}
    Click Create Reference
    Get Text    body    contains    Test Title

Create Article Reference
    Go To Add Reference Page
    Select Reference Type  article
    Set Reference Title  An Article Study
    Set Reference Author  Jane Doe
    Set Reference Journal  A Journal
    Set Reference Volume  5
    Set Reference Pages  10--20
    Set Reference Year  2020
    Set Tag    research, journal-article
    Click Create Reference
    Home Page Should Be Open
    Click  text="An Article Study"
    Get Text  body  *=  Journal: A Journal
    Get Text  body  *=  Volume: 5
    Get Text  body  *=  Pages: 10--20
    Get Text  body  *=  Year: 2020
    Get Text  body  *=  Tag: journal-article, research

Create Inproceedings Reference
    Go To Add Reference Page
    Select Reference Type  inproceeding
    Set Reference Title  A Paper
    Set Reference Author  Jane Doe
    Set Reference Book Title  Proceedings
    Set Reference Pages  1--9
    Set Reference Year  2021
    Set Tag    proceedings
    Click Create Reference
    Home Page Should Be Open
    Click  text=A Paper
    Get Text  body  *=  Book title: Proceedings
    Get Text  body  *=  Pages: 1--9
    Get Text  body  *=  Tag: proceedings

View Article Bibtex
    Go To Add Reference Page
    Select Reference Type  article
    Set Reference Title  An Article Study
    Set Reference Author  Jane Doe
    Set Reference Journal  A Journal
    Set Reference Volume  5
    Set Reference Pages  10--20
    Set Reference Year  2020
    Click Create Reference
    Go To  ${HOME_URL}
    Click  text="An Article Study"
    Click    css=.dove-toolbar a[aria-label="View BibTeX"]
    Get Text  body  *=  @article
    Get Text  body  *=  journal = {A Journal}

Sort References By Author
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Create Reference    Dune    Frank Herbert    1965
    Go To    ${HOME_URL}
    Click    css=thead a[href*="sort=author"]
    Get Text    css=tbody tr:nth-child(1) td:nth-child(2)    ==    Frank Herbert
    Click    css=thead a[href*="sort=author"]
    Get Text    css=tbody tr:nth-child(1) td:nth-child(2)    ==    J. R. R. Tolkien

Sort References By Year
    Create Reference    The Hobbit    J. R. R. Tolkien    1937
    Create Reference    Dune    Frank Herbert    1965
    Go To    ${HOME_URL}
    Click    css=thead a[href*="sort=year"]
    Get Text    css=tbody tr:nth-child(1) td:nth-child(4)    ==    1937
    Click    css=thead a[href*="sort=year"]
    Get Text    css=tbody tr:nth-child(1) td:nth-child(4)    ==    1965

Close DOVE From Title Bar
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> css=a[aria-label="Close DOVE"]
    Get Url    ==    ${HOME_URL}/desktop
    Get Element Count    iframe[name="dove-content"]    ==    0

    Click    .desktop-shortcut >> text=DOVE
    Get Text    iframe[name="dove-content"] >>> css=h1    ==    DOVE – Reference Management System

Close DOVE From File menu
    Open DOVE From Desktop
    Click    iframe[name="dove-content"] >>> text=File
    Click    iframe[name="dove-content"] >>> text=Close
    Get Url    ==    ${HOME_URL}/desktop
    Get Element Count    iframe[name="dove-content"]    ==    0

Resize DOVE Preserves Unfinished Reference Form
    Open DOVE From Desktop
    ${frame}=    Set Variable    iframe[name="dove-content"]
    Click    ${frame} >>> .dove-actions >> text=Add reference

    Fill Text    ${frame} >>> id=title     Unfinished Title
    Fill Text    ${frame} >>> id=author    Unfinished Author
    Fill Text    ${frame} >>> id=year      2023

    ${original_width}=     Get BoundingBox    css=.dove-window    width
    ${original_height}=    Get BoundingBox    css=.dove-window    height

    Click    ${frame} >>> css=a[aria-label="Maximize"]
    Get BoundingBox    css=.dove-window    width     >    ${original_width}
    Get BoundingBox    css=.dove-window    height    >    ${original_height}

    Click    ${frame} >>> css=a[aria-label="Minimize"]
    Get BoundingBox    css=.dove-window    width     ==    ${original_width}
    Get BoundingBox    css=.dove-window    height    ==    ${original_height}

    Get Property    ${frame} >>> id=title     value    ==    Unfinished Title
    Get Property    ${frame} >>> id=author    value    ==    Unfinished Author
    Get Property    ${frame} >>> id=year      value    ==    2023

Close Credits Window From Title Bar
    Go To    ${HOME_URL}/desktop
    Click    .desktop-shortcut >> text=credits.txt

    Wait For Elements State    css=.credits-window    visible    timeout=15s
    Click    css=.credits-window a[aria-label="Close Notepad"]

    Get Url    ==    ${HOME_URL}/desktop
    Get Element Count    css=.credits-window    ==    0

Search Results Are Ranked By Relevance
    Create Reference    Needle    Unrelated Author    2001
    Create Reference    Needle Starts Here    Unrelated Author    2002
    Create Reference    A Needle Story    Unrelated Author    2003
    Create Reference    Author Match    Needle Person    2004
    Go To Add Reference Page
    Select Reference Type    article
    Set Reference Title    Journal Match
    Set Reference Author    Other Person
    Set Reference Journal    Needle Journal
    Set Reference Volume    5
    Set Reference Pages    10--20
    Set Reference Year    2020
    Click Create Reference
    Open DOVE From Desktop
    Get Element Count    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    ==    1
    Get Text    iframe[name="dove-content"] >>> css=form.dove-search-form button    ==    Search
    Get Element Count    iframe[name="dove-content"] >>> css=.dove-toolbar > form.dove-search-form    ==    1
    Fill Text    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    NEEDLE
    Click    iframe[name="dove-content"] >>> css=form.dove-search-form button
    Get Element Count    iframe[name="dove-content"] >>> css=tbody tr    ==    5
    Get Text    iframe[name="dove-content"] >>> css=tbody tr:nth-child(1) a[href^="/reference/"]    ==    Needle
    Get Text    iframe[name="dove-content"] >>> css=tbody tr:nth-child(2) a[href^="/reference/"]    ==    Needle Starts Here
    Get Text    iframe[name="dove-content"] >>> css=tbody tr:nth-child(3) a[href^="/reference/"]    ==    A Needle Story
    Get Text    iframe[name="dove-content"] >>> css=tbody tr:nth-child(4) a[href^="/reference/"]    ==    Author Match
    Get Text    iframe[name="dove-content"] >>> css=tbody tr:nth-child(5) a[href^="/reference/"]    ==    Journal Match

Search Handles Punctuation And No Results
    Create Reference    C++ Reference Guide    Jane Doe    2024
    Open DOVE From Desktop
    Fill Text    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    C++
    Click    iframe[name="dove-content"] >>> css=form.dove-search-form button
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    1
    Get Text    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    C++ Reference Guide
    Fill Text    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    no-such-reference
    Click    iframe[name="dove-content"] >>> css=form.dove-search-form button
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    0
    Get Text    iframe[name="dove-content"] >>> css=tbody    *=    No references found for your search or filters.

Search Combines With Year And Tag Filters
    Create Reference    Solar Guide    Jane Doe    2020    research
    Create Reference    Solar Manual    Jane Doe    2018    research
    Create Reference    Solar Notes    Jane Doe    2020    notes
    Open DOVE From Desktop
    Fill Text    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    Solar
    Click    iframe[name="dove-content"] >>> css=form.dove-search-form button
    Click    iframe[name="dove-content"] >>> css=button[popovertarget="reference-filter"]
    Fill Text    iframe[name="dove-content"] >>> id=from-year    2020
    Check Checkbox    iframe[name="dove-content"] >>> css=input[name="tags"][value="research"]
    Click    iframe[name="dove-content"] >>> text=Apply filters
    Get Element Count    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    1
    Get Text    iframe[name="dove-content"] >>> css=tbody a[href^="/reference/"]    ==    Solar Guide
    Get Property    iframe[name="dove-content"] >>> css=form.dove-search-form input[type="search"]    value    ==    Solar

*** Keywords ***
Open DOVE From Desktop
    Go To    ${HOME_URL}/desktop
    Click    .desktop-shortcut >> text=DOVE
