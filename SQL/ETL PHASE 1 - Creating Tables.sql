USE SpotifyProducer2;
GO

-- Normalized Table

-- Songs Table
IF OBJECT_ID('dbo.Songs', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Songs(
        SongID INT IDENTITY(1,1) CONSTRAINT PK_Songs PRIMARY KEY, --Gives songs a unique ID number
        SongTitle NVARCHAR(500) NOT NULL,
        ArtistName NVARCHAR(500) NOT NULL,
        AlbumTitle NVARCHAR(500) NULL,
        CONSTRAINT UQ_Song_Artist UNIQUE (SongTitle, ArtistName) --Stops same song - same artist duplicates
    );
END;
GO

-- Producers Table
IF OBJECT_ID('dbo.Producers', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Producers(
        ProducerID INT IDENTITY(1,1) CONSTRAINT PK_Producers PRIMARY KEY, --Gives producers unique IDs
        ProducerName NVARCHAR(500) NOT NULL CONSTRAINT UQ_ProducerName UNIQUE  --Stores producer name and prevents duplicates
    );
END;
GO

-- SongProducers Junction Table (For Multiple Producers)
IF OBJECT_ID('dbo.SongProducers', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.SongProducers(
        SongID INT NOT NULL, 
        ProducerID INT NOT NULL,
        CONSTRAINT PK_SongProducers PRIMARY KEY (SongID, ProducerID),
        CONSTRAINT FK_SongProducers_Songs FOREIGN KEY (SongID) --Next 4 lines connect table back to the master songs and producer lists
            REFERENCES dbo.Songs(SongID) ON DELETE CASCADE, --Cascade is for the clean deletion of a song from master list
        CONSTRAINT FK_SongProducers_Producers FOREIGN KEY (ProducerID)
            REFERENCES dbo.Producers(ProducerID) ON DELETE CASCADE
    );
END;
GO

-- Log History Table
IF OBJECT_ID('dbo.StreamingLogs', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.StreamingLogs(
        LogID BIGINT IDENTITY(1,1) CONSTRAINT PK_StreamingLogs PRIMARY KEY, --Haves every scrobble ID'ed with a number
        SongID INT NOT NULL,
        PlayedAt DATETIME2 NULL, -- Stores date and time when scrobbled
        CONSTRAINT FK_StreamingLogs_Songs FOREIGN KEY (SongID)
            REFERENCES dbo.Songs(SongID)
    );
END;
GO
