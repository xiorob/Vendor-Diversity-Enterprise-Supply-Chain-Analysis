USE SpotifyProducer2;
GO

-- Populate Songs Table
INSERT INTO dbo.Songs (SongTitle, ArtistName, AlbumTitle)
SELECT
    st.[Song] AS SongTitle,
    st.[Artist] AS ArtistName,
    MAX(st.[Album]) AS AlbumTitle
FROM dbo.Staging_StreamingLogs st
WHERE st.[Song] IS NOT NULL
 AND st.[Artist] IS NOT NULL
 -- Filters songs out
 AND NOT EXISTS (
    SELECT 1
    FROM dbo.Songs s
    WHERE s.SongTitle = st.[Song]
     AND s.ArtistName = st.[Artist]
  )
 GROUP BY st.[Song], st.[Artist];
 GO

-- Splits Master Producers for multiple cells
INSERT INTO dbo.Producers (ProducerName)
SELECT DISTINCT 
    REPLACE(LTRIM(RTRIM(split.value)), '"', '') AS ProducerName--trims spaces and quotes
FROM dbo.Staging_StreamingLogs st 
CROSS APPLY string_split(st.[Producer], ',') split -- splits comma-strings into more rows
WHERE NULLIF(REPLACE(LTRIM(RTRIM(split.value)), '"', ''), '') IS NOT NULL --Prevents adding extra producers
    AND NOT EXISTS (
        SELECT 1
        FROM dbo.Producers p
        WHERE p.ProducerName = REPLACE(LTRIM(RTRIM(split.value)), '"', '')
    );
GO

-- Connect all tracks to credited producer(s)
INSERT INTO dbo.SongProducers (SongID, ProducerID)
SELECT DISTINCT
    s.SongID,
    p.ProducerID
FROM dbo.Staging_StreamingLogs st
CROSS APPLY string_split(st.[Producer], ',') split
INNER JOIN dbo.Songs s --joins with songs for the SongID
    ON st.[Song] = s.SongTitle AND st.[Artist] = s.ArtistName
INNER JOIN dbo.Producers p --joins with producers for ProducerID
    ON REPLACE(LTRIM(RTRIM(split.value)), '"', '') = p.ProducerName
WHERE NOT EXISTS ( --makes sure no mappings are duplicated
    SELECT 1
    FROM dbo.SongProducers sp
    WHERE sp.SongID = s.SongID AND sp.ProducerID = p.ProducerID
    );
GO

-- Steaming Log Occurrences
INSERT INTO dbo.StreamingLogs (SongID, PlayedAt)
SELECT
    s.SongID,
    TRY_CAST(st.[Date Scrobbled] AS DATETIME2)--converts dates in date in date scrobbled column to a standard timestamp
FROM dbo.Staging_StreamingLogs st
INNER JOIN dbo.Songs s
    ON st.[Song] = s.SongTitle AND st.[Artist] = s.ArtistName;
GO
