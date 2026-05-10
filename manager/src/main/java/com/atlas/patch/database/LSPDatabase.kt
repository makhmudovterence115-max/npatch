package com.atlas.patch.database

import androidx.room.Database
import androidx.room.RoomDatabase
import com.atlas.patch.database.dao.ModuleDao
import com.atlas.patch.database.dao.ScopeDao

import com.atlas.patch.database.entity.Module
import com.atlas.patch.database.entity.Scope

@Database(entities = [Module::class, Scope::class], version = 1)
abstract class LSPDatabase : RoomDatabase() {
    abstract fun moduleDao(): ModuleDao
    abstract fun scopeDao(): ScopeDao
}
