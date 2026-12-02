// =====================================================================
// SWYNEX Technologies - Task 1: Data Cleaning & Preparation
// Power Query (M) script : query name "Cleaned_Data_PQ"
// Source : the Excel Table "tbl_Raw" on sheet Raw_Data (original values, unchanged)
// How to use: Data > Get Data > From Other Sources > Blank Query >
//             Home > Advanced Editor > paste this whole script > Done
// Refresh   : Data > Refresh All re-runs every step below.
// =====================================================================
let
    // 1. Import: read the raw Excel Table (every column as text, exactly as in the CSV)
    Source = Excel.CurrentWorkbook(){[Name = "tbl_Raw"]}[Content],
    RawAsText = Table.TransformColumnTypes(
        Source,
        List.Transform(Table.ColumnNames(Source), each {_, type text})
    ),

    // 2. Remove exact duplicate rows (all 13 columns identical)  -> 483 rows removed
    RemovedExactDuplicates = Table.Distinct(RawAsText),

    // 3. Remove the one misaligned/corrupted record (its Category holds the number "1.9")
    RemovedMisalignedRow = Table.SelectRows(
        RemovedExactDuplicates,
        each (try Number.FromText([Category], "en-US") otherwise null) = null
    ),

    // 4. Standardise missing values: the text "NaN" and empty text become real nulls
    ReplacedNaN = Table.ReplaceValue(RemovedMisalignedRow, "NaN", null, Replacer.ReplaceValue,
        Table.ColumnNames(RemovedMisalignedRow)),
    ReplacedEmpty = Table.ReplaceValue(ReplacedNaN, "", null, Replacer.ReplaceValue,
        Table.ColumnNames(ReplacedNaN)),

    // 5. TRIM + CLEAN every text column (removes leading/trailing spaces, non-printing characters)
    TrimmedCleaned = Table.TransformColumns(
        ReplacedEmpty,
        List.Transform(Table.ColumnNames(ReplacedEmpty),
            each {_, each if _ = null then null else Text.Trim(Text.Clean(_)), type nullable text})
    ),

    // 6. Category: "ART_AND_DESIGN" -> "Art & Design" (matches the Genres naming style)
    CategoryLabels = Table.TransformColumns(
        TrimmedCleaned,
        {{"Category", each Text.Proper(Text.Replace(Text.Replace(_, "_AND_", " & "), "_", " ")), type text}}
    ),

    // 7. Genres: fix the repeated token "Education;Education" -> "Education"
    FixedGenres = Table.ReplaceValue(CategoryLabels, "Education;Education", "Education",
        Replacer.ReplaceValue, {"Genres"}),

    // 8. Typed / standardised columns
    AddType = Table.AddColumn(FixedGenres, "Type_Clean",
        each if [Type] <> null then [Type] else if [Price] = "0" then "Free" else "Paid", type text),
    AddRating = Table.AddColumn(AddType, "Rating_Num",
        each if [Rating] = null then null else Number.FromText([Rating], "en-US"), type nullable number),
    AddReviews = Table.AddColumn(AddRating, "Reviews_Num",
        each Int64.From(Number.FromText([Reviews], "en-US")), Int64.Type),
    AddSizeMB = Table.AddColumn(AddReviews, "Size_MB",
        each let s = [Size] in
            if Text.EndsWith(s, "M") then Number.FromText(Text.Start(s, Text.Length(s) - 1), "en-US")
            else if Text.EndsWith(s, "k") then Number.FromText(Text.Start(s, Text.Length(s) - 1), "en-US") / 1024
            else null,
        type nullable number),
    AddSizeVaries = Table.AddColumn(AddSizeMB, "Size_Varies_With_Device",
        each if [Size] = "Varies with device" then "Yes" else "No", type text),
    AddInstalls = Table.AddColumn(AddSizeVaries, "Installs_Num",
        each Int64.From(Number.FromText(Text.Remove([Installs], {",", "+"}), "en-US")), Int64.Type),
    AddPrice = Table.AddColumn(AddInstalls, "Price_USD",
        each Number.FromText(Text.Remove([Price], {"$"}), "en-US"), type number),
    AddDate = Table.AddColumn(AddPrice, "Last_Updated",
        each Date.FromText([Last Updated], "en-US"), type date),
    AddCurrentVer = Table.AddColumn(AddDate, "Current_Ver",
        each if [Current Ver] = null then "Unknown" else [Current Ver], type text),
    AddAndroidVer = Table.AddColumn(AddCurrentVer, "Android_Ver",
        each if [Android Ver] = null then "Unknown" else [Android Ver], type text),

    // 9. Remove near-duplicates: same App + same Category scraped more than once.
    //    Keep the record with the most Reviews (latest snapshot). Ties keep the first row.
    AddRowID = Table.AddIndexColumn(AddAndroidVer, "Row_ID", 0, 1, Int64.Type),
    GroupedAppCategory = Table.Group(
        AddRowID, {"App", "Category"},
        {{"Best", each Table.First(Table.Sort(_, {{"Reviews_Num", Order.Descending}, {"Row_ID", Order.Ascending}})), type record}}
    ),
    KeptBestRecord = Table.FromRecords(GroupedAppCategory[Best]),
    RestoredOrder = Table.Sort(KeptBestRecord, {{"Row_ID", Order.Ascending}}),

    // 10. Split Genres into Primary / Secondary genre (delimiter ";")
    AddPrimaryGenre = Table.AddColumn(RestoredOrder, "Primary_Genre",
        each List.First(Text.Split([Genres], ";")), type text),
    AddSecondaryGenre = Table.AddColumn(AddPrimaryGenre, "Secondary_Genre",
        each let p = Text.Split([Genres], ";") in if List.Count(p) > 1 then p{1} else "No Secondary Genre", type text),

    // 11. Final column selection, names and data types
    Selected = Table.SelectColumns(AddSecondaryGenre,
        {"App", "Category", "Rating_Num", "Reviews_Num", "Size_MB", "Size_Varies_With_Device",
         "Installs_Num", "Type_Clean", "Price_USD", "Content Rating", "Genres",
         "Primary_Genre", "Secondary_Genre", "Last_Updated", "Current_Ver", "Android_Ver"}),
    Renamed = Table.RenameColumns(Selected,
        {{"Rating_Num", "Rating"}, {"Reviews_Num", "Reviews"}, {"Installs_Num", "Installs"},
         {"Type_Clean", "Type"}, {"Content Rating", "Content_Rating"}}),
    FinalTypes = Table.TransformColumnTypes(Renamed,
        {{"App", type text}, {"Category", type text}, {"Rating", type number}, {"Reviews", Int64.Type},
         {"Size_MB", type number}, {"Size_Varies_With_Device", type text}, {"Installs", Int64.Type},
         {"Type", type text}, {"Price_USD", type number}, {"Content_Rating", type text},
         {"Genres", type text}, {"Primary_Genre", type text}, {"Secondary_Genre", type text},
         {"Last_Updated", type date}, {"Current_Ver", type text}, {"Android_Ver", type text}})
in
    FinalTypes
// Expected result: 9,744 rows x 16 columns
