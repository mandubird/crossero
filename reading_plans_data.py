# -*- coding: utf-8 -*-
"""성경 읽기표 여러 가지(맥체인·90일·신약) 데이터. build_reading_plans.py 가 쓴다.

맥체인 읽기표: 로버트 머리 맥체인(Robert Murray M'Cheyne)이 1842년에 만든 읽기표(Calendar for Daily Readings).
  저자 사후 170년이 넘은 공개 자료. 아래 365일 목록은 공개 자료 두 곳(STEP Bible의 맥체인 읽기 표를 옮긴
  github.com/speric/mcheyne-api plan.json, github.com/willswire/mcheyne PlanConstants.swift)을 2026-12-12에
  하나씩 맞춰 본 것이다. 두 자료는 365일 × 4개 모두 같은 범위였고(표기만 '12:22ff' / '12:22-51'처럼 다름),
  여기에는 끝 절까지 적힌 쪽을 옮겼다. 순서: 가정 1, 가정 2, 개인 1, 개인 2.
90일·신약 읽기표: 십자가로세로가 개역한글 절 수에 맞춰 직접 나눈 것(장을 자르지 않음)."""
import datetime
import re

import reading_data as rd
from verse_lib import KO_BOOKS

START = datetime.date(2027, 1, 1)

EN = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
      "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
      "Ecclesiastes", "Song of Songs", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
      "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi",
      "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
      "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon",
      "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation"]
EN2I = {n: i for i, n in enumerate(EN, 1)}

MCHEYNE_EN = [
    ("Genesis 1", "Matthew 1", "Ezra 1", "Acts 1"),  # 1
    ("Genesis 2", "Matthew 2", "Ezra 2", "Acts 2"),  # 2
    ("Genesis 3", "Matthew 3", "Ezra 3", "Acts 3"),  # 3
    ("Genesis 4", "Matthew 4", "Ezra 4", "Acts 4"),  # 4
    ("Genesis 5", "Matthew 5", "Ezra 5", "Acts 5"),  # 5
    ("Genesis 6", "Matthew 6", "Ezra 6", "Acts 6"),  # 6
    ("Genesis 7", "Matthew 7", "Ezra 7", "Acts 7"),  # 7
    ("Genesis 8", "Matthew 8", "Ezra 8", "Acts 8"),  # 8
    ("Genesis 9-10", "Matthew 9", "Ezra 9", "Acts 9"),  # 9
    ("Genesis 11", "Matthew 10", "Ezra 10", "Acts 10"),  # 10
    ("Genesis 12", "Matthew 11", "Nehemiah 1", "Acts 11"),  # 11
    ("Genesis 13", "Matthew 12", "Nehemiah 2", "Acts 12"),  # 12
    ("Genesis 14", "Matthew 13", "Nehemiah 3", "Acts 13"),  # 13
    ("Genesis 15", "Matthew 14", "Nehemiah 4", "Acts 14"),  # 14
    ("Genesis 16", "Matthew 15", "Nehemiah 5", "Acts 15"),  # 15
    ("Genesis 17", "Matthew 16", "Nehemiah 6", "Acts 16"),  # 16
    ("Genesis 18", "Matthew 17", "Nehemiah 7", "Acts 17"),  # 17
    ("Genesis 19", "Matthew 18", "Nehemiah 8", "Acts 18"),  # 18
    ("Genesis 20", "Matthew 19", "Nehemiah 9", "Acts 19"),  # 19
    ("Genesis 21", "Matthew 20", "Nehemiah 10", "Acts 20"),  # 20
    ("Genesis 22", "Matthew 21", "Nehemiah 11", "Acts 21"),  # 21
    ("Genesis 23", "Matthew 22", "Nehemiah 12", "Acts 22"),  # 22
    ("Genesis 24", "Matthew 23", "Nehemiah 13", "Acts 23"),  # 23
    ("Genesis 25", "Matthew 24", "Esther 1", "Acts 24"),  # 24
    ("Genesis 26", "Matthew 25", "Esther 2", "Acts 25"),  # 25
    ("Genesis 27", "Matthew 26", "Esther 3", "Acts 26"),  # 26
    ("Genesis 28", "Matthew 27", "Esther 4", "Acts 27"),  # 27
    ("Genesis 29", "Matthew 28", "Esther 5", "Acts 28"),  # 28
    ("Genesis 30", "Mark 1", "Esther 6", "Romans 1"),  # 29
    ("Genesis 31", "Mark 2", "Esther 7", "Romans 2"),  # 30
    ("Genesis 32", "Mark 3", "Esther 8", "Romans 3"),  # 31
    ("Genesis 33", "Mark 4", "Esther 9-10", "Romans 4"),  # 32
    ("Genesis 34", "Mark 5", "Job 1", "Romans 5"),  # 33
    ("Genesis 35-36", "Mark 6", "Job 2", "Romans 6"),  # 34
    ("Genesis 37", "Mark 7", "Job 3", "Romans 7"),  # 35
    ("Genesis 38", "Mark 8", "Job 4", "Romans 8"),  # 36
    ("Genesis 39", "Mark 9", "Job 5", "Romans 9"),  # 37
    ("Genesis 40", "Mark 10", "Job 6", "Romans 10"),  # 38
    ("Genesis 41", "Mark 11", "Job 7", "Romans 11"),  # 39
    ("Genesis 42", "Mark 12", "Job 8", "Romans 12"),  # 40
    ("Genesis 43", "Mark 13", "Job 9", "Romans 13"),  # 41
    ("Genesis 44", "Mark 14", "Job 10", "Romans 14"),  # 42
    ("Genesis 45", "Mark 15", "Job 11", "Romans 15"),  # 43
    ("Genesis 46", "Mark 16", "Job 12", "Romans 16"),  # 44
    ("Genesis 47", "Luke 1:1-38", "Job 13", "1 Corinthians 1"),  # 45
    ("Genesis 48", "Luke 1:39-80", "Job 14", "1 Corinthians 2"),  # 46
    ("Genesis 49", "Luke 2", "Job 15", "1 Corinthians 3"),  # 47
    ("Genesis 50", "Luke 3", "Job 16-17", "1 Corinthians 4"),  # 48
    ("Exodus 1", "Luke 4", "Job 18", "1 Corinthians 5"),  # 49
    ("Exodus 2", "Luke 5", "Job 19", "1 Corinthians 6"),  # 50
    ("Exodus 3", "Luke 6", "Job 20", "1 Corinthians 7"),  # 51
    ("Exodus 4", "Luke 7", "Job 21", "1 Corinthians 8"),  # 52
    ("Exodus 5", "Luke 8", "Job 22", "1 Corinthians 9"),  # 53
    ("Exodus 6", "Luke 9", "Job 23", "1 Corinthians 10"),  # 54
    ("Exodus 7", "Luke 10", "Job 24", "1 Corinthians 11"),  # 55
    ("Exodus 8", "Luke 11", "Job 25-26", "1 Corinthians 12"),  # 56
    ("Exodus 9", "Luke 12", "Job 27", "1 Corinthians 13"),  # 57
    ("Exodus 10", "Luke 13", "Job 28", "1 Corinthians 14"),  # 58
    ("Exodus 11:1-12:21", "Luke 14", "Job 29", "1 Corinthians 15"),  # 59
    ("Exodus 12:22-51", "Luke 15", "Job 30", "1 Corinthians 16"),  # 60
    ("Exodus 13", "Luke 16", "Job 31", "2 Corinthians 1"),  # 61
    ("Exodus 14", "Luke 17", "Job 32", "2 Corinthians 2"),  # 62
    ("Exodus 15", "Luke 18", "Job 33", "2 Corinthians 3"),  # 63
    ("Exodus 16", "Luke 19", "Job 34", "2 Corinthians 4"),  # 64
    ("Exodus 17", "Luke 20", "Job 35", "2 Corinthians 5"),  # 65
    ("Exodus 18", "Luke 21", "Job 36", "2 Corinthians 6"),  # 66
    ("Exodus 19", "Luke 22", "Job 37", "2 Corinthians 7"),  # 67
    ("Exodus 20", "Luke 23", "Job 38", "2 Corinthians 8"),  # 68
    ("Exodus 21", "Luke 24", "Job 39", "2 Corinthians 9"),  # 69
    ("Exodus 22", "John 1", "Job 40", "2 Corinthians 10"),  # 70
    ("Exodus 23", "John 2", "Job 41", "2 Corinthians 11"),  # 71
    ("Exodus 24", "John 3", "Job 42", "2 Corinthians 12"),  # 72
    ("Exodus 25", "John 4", "Proverbs 1", "2 Corinthians 13"),  # 73
    ("Exodus 26", "John 5", "Proverbs 2", "Galatians 1"),  # 74
    ("Exodus 27", "John 6", "Proverbs 3", "Galatians 2"),  # 75
    ("Exodus 28", "John 7", "Proverbs 4", "Galatians 3"),  # 76
    ("Exodus 29", "John 8", "Proverbs 5", "Galatians 4"),  # 77
    ("Exodus 30", "John 9", "Proverbs 6", "Galatians 5"),  # 78
    ("Exodus 31", "John 10", "Proverbs 7", "Galatians 6"),  # 79
    ("Exodus 32", "John 11", "Proverbs 8", "Ephesians 1"),  # 80
    ("Exodus 33", "John 12", "Proverbs 9", "Ephesians 2"),  # 81
    ("Exodus 34", "John 13", "Proverbs 10", "Ephesians 3"),  # 82
    ("Exodus 35", "John 14", "Proverbs 11", "Ephesians 4"),  # 83
    ("Exodus 36", "John 15", "Proverbs 12", "Ephesians 5"),  # 84
    ("Exodus 37", "John 16", "Proverbs 13", "Ephesians 6"),  # 85
    ("Exodus 38", "John 17", "Proverbs 14", "Philippians 1"),  # 86
    ("Exodus 39", "John 18", "Proverbs 15", "Philippians 2"),  # 87
    ("Exodus 40", "John 19", "Proverbs 16", "Philippians 3"),  # 88
    ("Leviticus 1", "John 20", "Proverbs 17", "Philippians 4"),  # 89
    ("Leviticus 2-3", "John 21", "Proverbs 18", "Colossians 1"),  # 90
    ("Leviticus 4", "Psalms 1-2", "Proverbs 19", "Colossians 2"),  # 91
    ("Leviticus 5", "Psalms 3-4", "Proverbs 20", "Colossians 3"),  # 92
    ("Leviticus 6", "Psalms 5-6", "Proverbs 21", "Colossians 4"),  # 93
    ("Leviticus 7", "Psalms 7-8", "Proverbs 22", "1 Thessalonians 1"),  # 94
    ("Leviticus 8", "Psalms 9", "Proverbs 23", "1 Thessalonians 2"),  # 95
    ("Leviticus 9", "Psalms 10", "Proverbs 24", "1 Thessalonians 3"),  # 96
    ("Leviticus 10", "Psalms 11-12", "Proverbs 25", "1 Thessalonians 4"),  # 97
    ("Leviticus 11-12", "Psalms 13-14", "Proverbs 26", "1 Thessalonians 5"),  # 98
    ("Leviticus 13", "Psalms 15-16", "Proverbs 27", "2 Thessalonians 1"),  # 99
    ("Leviticus 14", "Psalms 17", "Proverbs 28", "2 Thessalonians 2"),  # 100
    ("Leviticus 15", "Psalms 18", "Proverbs 29", "2 Thessalonians 3"),  # 101
    ("Leviticus 16", "Psalms 19", "Proverbs 30", "1 Timothy 1"),  # 102
    ("Leviticus 17", "Psalms 20-21", "Proverbs 31", "1 Timothy 2"),  # 103
    ("Leviticus 18", "Psalms 22", "Ecclesiastes 1", "1 Timothy 3"),  # 104
    ("Leviticus 19", "Psalms 23-24", "Ecclesiastes 2", "1 Timothy 4"),  # 105
    ("Leviticus 20", "Psalms 25", "Ecclesiastes 3", "1 Timothy 5"),  # 106
    ("Leviticus 21", "Psalms 26-27", "Ecclesiastes 4", "1 Timothy 6"),  # 107
    ("Leviticus 22", "Psalms 28-29", "Ecclesiastes 5", "2 Timothy 1"),  # 108
    ("Leviticus 23", "Psalms 30", "Ecclesiastes 6", "2 Timothy 2"),  # 109
    ("Leviticus 24", "Psalms 31", "Ecclesiastes 7", "2 Timothy 3"),  # 110
    ("Leviticus 25", "Psalms 32", "Ecclesiastes 8", "2 Timothy 4"),  # 111
    ("Leviticus 26", "Psalms 33", "Ecclesiastes 9", "Titus 1"),  # 112
    ("Leviticus 27", "Psalms 34", "Ecclesiastes 10", "Titus 2"),  # 113
    ("Numbers 1", "Psalms 35", "Ecclesiastes 11", "Titus 3"),  # 114
    ("Numbers 2", "Psalms 36", "Ecclesiastes 12", "Philemon 1"),  # 115
    ("Numbers 3", "Psalms 37", "Song of Songs 1", "Hebrews 1"),  # 116
    ("Numbers 4", "Psalms 38", "Song of Songs 2", "Hebrews 2"),  # 117
    ("Numbers 5", "Psalms 39", "Song of Songs 3", "Hebrews 3"),  # 118
    ("Numbers 6", "Psalms 40-41", "Song of Songs 4", "Hebrews 4"),  # 119
    ("Numbers 7", "Psalms 42-43", "Song of Songs 5", "Hebrews 5"),  # 120
    ("Numbers 8", "Psalms 44", "Song of Songs 6", "Hebrews 6"),  # 121
    ("Numbers 9", "Psalms 45", "Song of Songs 7", "Hebrews 7"),  # 122
    ("Numbers 10", "Psalms 46-47", "Song of Songs 8", "Hebrews 8"),  # 123
    ("Numbers 11", "Psalms 48", "Isaiah 1", "Hebrews 9"),  # 124
    ("Numbers 12-13", "Psalms 49", "Isaiah 2", "Hebrews 10"),  # 125
    ("Numbers 14", "Psalms 50", "Isaiah 3-4", "Hebrews 11"),  # 126
    ("Numbers 15", "Psalms 51", "Isaiah 5", "Hebrews 12"),  # 127
    ("Numbers 16", "Psalms 52-54", "Isaiah 6", "Hebrews 13"),  # 128
    ("Numbers 17-18", "Psalms 55", "Isaiah 7", "James 1"),  # 129
    ("Numbers 19", "Psalms 56-57", "Isaiah 8:1-9:7", "James 2"),  # 130
    ("Numbers 20", "Psalms 58-59", "Isaiah 9:8-10:4", "James 3"),  # 131
    ("Numbers 21", "Psalms 60-61", "Isaiah 10:5-34", "James 4"),  # 132
    ("Numbers 22", "Psalms 62-63", "Isaiah 11-12", "James 5"),  # 133
    ("Numbers 23", "Psalms 64-65", "Isaiah 13", "1 Peter 1"),  # 134
    ("Numbers 24", "Psalms 66-67", "Isaiah 14", "1 Peter 2"),  # 135
    ("Numbers 25", "Psalms 68", "Isaiah 15", "1 Peter 3"),  # 136
    ("Numbers 26", "Psalms 69", "Isaiah 16", "1 Peter 4"),  # 137
    ("Numbers 27", "Psalms 70-71", "Isaiah 17-18", "1 Peter 5"),  # 138
    ("Numbers 28", "Psalms 72", "Isaiah 19-20", "2 Peter 1"),  # 139
    ("Numbers 29", "Psalms 73", "Isaiah 21", "2 Peter 2"),  # 140
    ("Numbers 30", "Psalms 74", "Isaiah 22", "2 Peter 3"),  # 141
    ("Numbers 31", "Psalms 75-76", "Isaiah 23", "1 John 1"),  # 142
    ("Numbers 32", "Psalms 77", "Isaiah 24", "1 John 2"),  # 143
    ("Numbers 33", "Psalms 78:1-37", "Isaiah 25", "1 John 3"),  # 144
    ("Numbers 34", "Psalms 78:38-72", "Isaiah 26", "1 John 4"),  # 145
    ("Numbers 35", "Psalms 79", "Isaiah 27", "1 John 5"),  # 146
    ("Numbers 36", "Psalms 80", "Isaiah 28", "2 John 1"),  # 147
    ("Deuteronomy 1", "Psalms 81-82", "Isaiah 29", "3 John 1"),  # 148
    ("Deuteronomy 2", "Psalms 83-84", "Isaiah 30", "Jude 1"),  # 149
    ("Deuteronomy 3", "Psalms 85", "Isaiah 31", "Revelation 1"),  # 150
    ("Deuteronomy 4", "Psalms 86-87", "Isaiah 32", "Revelation 2"),  # 151
    ("Deuteronomy 5", "Psalms 88", "Isaiah 33", "Revelation 3"),  # 152
    ("Deuteronomy 6", "Psalms 89", "Isaiah 34", "Revelation 4"),  # 153
    ("Deuteronomy 7", "Psalms 90", "Isaiah 35", "Revelation 5"),  # 154
    ("Deuteronomy 8", "Psalms 91", "Isaiah 36", "Revelation 6"),  # 155
    ("Deuteronomy 9", "Psalms 92-93", "Isaiah 37", "Revelation 7"),  # 156
    ("Deuteronomy 10", "Psalms 94", "Isaiah 38", "Revelation 8"),  # 157
    ("Deuteronomy 11", "Psalms 95-96", "Isaiah 39", "Revelation 9"),  # 158
    ("Deuteronomy 12", "Psalms 97-98", "Isaiah 40", "Revelation 10"),  # 159
    ("Deuteronomy 13-14", "Psalms 99-101", "Isaiah 41", "Revelation 11"),  # 160
    ("Deuteronomy 15", "Psalms 102", "Isaiah 42", "Revelation 12"),  # 161
    ("Deuteronomy 16", "Psalms 103", "Isaiah 43", "Revelation 13"),  # 162
    ("Deuteronomy 17", "Psalms 104", "Isaiah 44", "Revelation 14"),  # 163
    ("Deuteronomy 18", "Psalms 105", "Isaiah 45", "Revelation 15"),  # 164
    ("Deuteronomy 19", "Psalms 106", "Isaiah 46", "Revelation 16"),  # 165
    ("Deuteronomy 20", "Psalms 107", "Isaiah 47", "Revelation 17"),  # 166
    ("Deuteronomy 21", "Psalms 108-109", "Isaiah 48", "Revelation 18"),  # 167
    ("Deuteronomy 22", "Psalms 110-111", "Isaiah 49", "Revelation 19"),  # 168
    ("Deuteronomy 23", "Psalms 112-113", "Isaiah 50", "Revelation 20"),  # 169
    ("Deuteronomy 24", "Psalms 114-115", "Isaiah 51", "Revelation 21"),  # 170
    ("Deuteronomy 25", "Psalms 116", "Isaiah 52", "Revelation 22"),  # 171
    ("Deuteronomy 26", "Psalms 117-118", "Isaiah 53", "Matthew 1"),  # 172
    ("Deuteronomy 27:1-28:19", "Psalms 119:1-24", "Isaiah 54", "Matthew 2"),  # 173
    ("Deuteronomy 28:20-68", "Psalms 119:25-48", "Isaiah 55", "Matthew 3"),  # 174
    ("Deuteronomy 29", "Psalms 119:49-72", "Isaiah 56", "Matthew 4"),  # 175
    ("Deuteronomy 30", "Psalms 119:73-96", "Isaiah 57", "Matthew 5"),  # 176
    ("Deuteronomy 31", "Psalms 119:97-120", "Isaiah 58", "Matthew 6"),  # 177
    ("Deuteronomy 32", "Psalms 119:121-144", "Isaiah 59", "Matthew 7"),  # 178
    ("Deuteronomy 33-34", "Psalms 119:145-176", "Isaiah 60", "Matthew 8"),  # 179
    ("Joshua 1", "Psalms 120-122", "Isaiah 61", "Matthew 9"),  # 180
    ("Joshua 2", "Psalms 123-125", "Isaiah 62", "Matthew 10"),  # 181
    ("Joshua 3", "Psalms 126-128", "Isaiah 63", "Matthew 11"),  # 182
    ("Joshua 4", "Psalms 129-131", "Isaiah 64", "Matthew 12"),  # 183
    ("Joshua 5:1-6:5", "Psalms 132-134", "Isaiah 65", "Matthew 13"),  # 184
    ("Joshua 6:6-27", "Psalms 135-136", "Isaiah 66", "Matthew 14"),  # 185
    ("Joshua 7", "Psalms 137-138", "Jeremiah 1", "Matthew 15"),  # 186
    ("Joshua 8", "Psalms 139", "Jeremiah 2", "Matthew 16"),  # 187
    ("Joshua 9", "Psalms 140-141", "Jeremiah 3", "Matthew 17"),  # 188
    ("Joshua 10", "Psalms 142-143", "Jeremiah 4", "Matthew 18"),  # 189
    ("Joshua 11", "Psalms 144", "Jeremiah 5", "Matthew 19"),  # 190
    ("Joshua 12-13", "Psalms 145", "Jeremiah 6", "Matthew 20"),  # 191
    ("Joshua 14-15", "Psalms 146-147", "Jeremiah 7", "Matthew 21"),  # 192
    ("Joshua 16-17", "Psalms 148", "Jeremiah 8", "Matthew 22"),  # 193
    ("Joshua 18-19", "Psalms 149-150", "Jeremiah 9", "Matthew 23"),  # 194
    ("Joshua 20-21", "Acts 1", "Jeremiah 10", "Matthew 24"),  # 195
    ("Joshua 22", "Acts 2", "Jeremiah 11", "Matthew 25"),  # 196
    ("Joshua 23", "Acts 3", "Jeremiah 12", "Matthew 26"),  # 197
    ("Joshua 24", "Acts 4", "Jeremiah 13", "Matthew 27"),  # 198
    ("Judges 1", "Acts 5", "Jeremiah 14", "Matthew 28"),  # 199
    ("Judges 2", "Acts 6", "Jeremiah 15", "Mark 1"),  # 200
    ("Judges 3", "Acts 7", "Jeremiah 16", "Mark 2"),  # 201
    ("Judges 4", "Acts 8", "Jeremiah 17", "Mark 3"),  # 202
    ("Judges 5", "Acts 9", "Jeremiah 18", "Mark 4"),  # 203
    ("Judges 6", "Acts 10", "Jeremiah 19", "Mark 5"),  # 204
    ("Judges 7", "Acts 11", "Jeremiah 20", "Mark 6"),  # 205
    ("Judges 8", "Acts 12", "Jeremiah 21", "Mark 7"),  # 206
    ("Judges 9", "Acts 13", "Jeremiah 22", "Mark 8"),  # 207
    ("Judges 10:1-11:11", "Acts 14", "Jeremiah 23", "Mark 9"),  # 208
    ("Judges 11:12-40", "Acts 15", "Jeremiah 24", "Mark 10"),  # 209
    ("Judges 12", "Acts 16", "Jeremiah 25", "Mark 11"),  # 210
    ("Judges 13", "Acts 17", "Jeremiah 26", "Mark 12"),  # 211
    ("Judges 14", "Acts 18", "Jeremiah 27", "Mark 13"),  # 212
    ("Judges 15", "Acts 19", "Jeremiah 28", "Mark 14"),  # 213
    ("Judges 16", "Acts 20", "Jeremiah 29", "Mark 15"),  # 214
    ("Judges 17", "Acts 21", "Jeremiah 30-31", "Mark 16"),  # 215
    ("Judges 18", "Acts 22", "Jeremiah 32", "Psalms 1-2"),  # 216
    ("Judges 19", "Acts 23", "Jeremiah 33", "Psalms 3-4"),  # 217
    ("Judges 20", "Acts 24", "Jeremiah 34", "Psalms 5-6"),  # 218
    ("Judges 21", "Acts 25", "Jeremiah 35", "Psalms 7-8"),  # 219
    ("Ruth 1", "Acts 26", "Jeremiah 36,45", "Psalms 9"),  # 220
    ("Ruth 2", "Acts 27", "Jeremiah 37", "Psalms 10"),  # 221
    ("Ruth 3-4", "Acts 28", "Jeremiah 38", "Psalms 11-12"),  # 222
    ("1 Samuel 1", "Romans 1", "Jeremiah 39", "Psalms 13-14"),  # 223
    ("1 Samuel 2", "Romans 2", "Jeremiah 40", "Psalms 15-16"),  # 224
    ("1 Samuel 3", "Romans 3", "Jeremiah 41", "Psalms 17"),  # 225
    ("1 Samuel 4", "Romans 4", "Jeremiah 42", "Psalms 18"),  # 226
    ("1 Samuel 5-6", "Romans 5", "Jeremiah 43", "Psalms 19"),  # 227
    ("1 Samuel 7-8", "Romans 6", "Jeremiah 44", "Psalms 20-21"),  # 228
    ("1 Samuel 9", "Romans 7", "Jeremiah 46", "Psalms 22"),  # 229
    ("1 Samuel 10", "Romans 8", "Jeremiah 47", "Psalms 23-24"),  # 230
    ("1 Samuel 11", "Romans 9", "Jeremiah 48", "Psalms 25"),  # 231
    ("1 Samuel 12", "Romans 10", "Jeremiah 49", "Psalms 26-27"),  # 232
    ("1 Samuel 13", "Romans 11", "Jeremiah 50", "Psalms 28-29"),  # 233
    ("1 Samuel 14", "Romans 12", "Jeremiah 51", "Psalms 30"),  # 234
    ("1 Samuel 15", "Romans 13", "Jeremiah 52", "Psalms 31"),  # 235
    ("1 Samuel 16", "Romans 14", "Lamentations 1", "Psalms 32"),  # 236
    ("1 Samuel 17", "Romans 15", "Lamentations 2", "Psalms 33"),  # 237
    ("1 Samuel 18", "Romans 16", "Lamentations 3", "Psalms 34"),  # 238
    ("1 Samuel 19", "1 Corinthians 1", "Lamentations 4", "Psalms 35"),  # 239
    ("1 Samuel 20", "1 Corinthians 2", "Lamentations 5", "Psalms 36"),  # 240
    ("1 Samuel 21-22", "1 Corinthians 3", "Ezekiel 1", "Psalms 37"),  # 241
    ("1 Samuel 23", "1 Corinthians 4", "Ezekiel 2", "Psalms 38"),  # 242
    ("1 Samuel 24", "1 Corinthians 5", "Ezekiel 3", "Psalms 39"),  # 243
    ("1 Samuel 25", "1 Corinthians 6", "Ezekiel 4", "Psalms 40-41"),  # 244
    ("1 Samuel 26", "1 Corinthians 7", "Ezekiel 5", "Psalms 42-43"),  # 245
    ("1 Samuel 27", "1 Corinthians 8", "Ezekiel 6", "Psalms 44"),  # 246
    ("1 Samuel 28", "1 Corinthians 9", "Ezekiel 7", "Psalms 45"),  # 247
    ("1 Samuel 29-30", "1 Corinthians 10", "Ezekiel 8", "Psalms 46-47"),  # 248
    ("1 Samuel 31", "1 Corinthians 11", "Ezekiel 9", "Psalms 48"),  # 249
    ("2 Samuel 1", "1 Corinthians 12", "Ezekiel 10", "Psalms 49"),  # 250
    ("2 Samuel 2", "1 Corinthians 13", "Ezekiel 11", "Psalms 50"),  # 251
    ("2 Samuel 3", "1 Corinthians 14", "Ezekiel 12", "Psalms 51"),  # 252
    ("2 Samuel 4-5", "1 Corinthians 15", "Ezekiel 13", "Psalms 52-54"),  # 253
    ("2 Samuel 6", "1 Corinthians 16", "Ezekiel 14", "Psalms 55"),  # 254
    ("2 Samuel 7", "2 Corinthians 1", "Ezekiel 15", "Psalms 56-57"),  # 255
    ("2 Samuel 8-9", "2 Corinthians 2", "Ezekiel 16", "Psalms 58-59"),  # 256
    ("2 Samuel 10", "2 Corinthians 3", "Ezekiel 17", "Psalms 60-61"),  # 257
    ("2 Samuel 11", "2 Corinthians 4", "Ezekiel 18", "Psalms 62-63"),  # 258
    ("2 Samuel 12", "2 Corinthians 5", "Ezekiel 19", "Psalms 64-65"),  # 259
    ("2 Samuel 13", "2 Corinthians 6", "Ezekiel 20", "Psalms 66-67"),  # 260
    ("2 Samuel 14", "2 Corinthians 7", "Ezekiel 21", "Psalms 68"),  # 261
    ("2 Samuel 15", "2 Corinthians 8", "Ezekiel 22", "Psalms 69"),  # 262
    ("2 Samuel 16", "2 Corinthians 9", "Ezekiel 23", "Psalms 70-71"),  # 263
    ("2 Samuel 17", "2 Corinthians 10", "Ezekiel 24", "Psalms 72"),  # 264
    ("2 Samuel 18", "2 Corinthians 11", "Ezekiel 25", "Psalms 73"),  # 265
    ("2 Samuel 19", "2 Corinthians 12", "Ezekiel 26", "Psalms 74"),  # 266
    ("2 Samuel 20", "2 Corinthians 13", "Ezekiel 27", "Psalms 75-76"),  # 267
    ("2 Samuel 21", "Galatians 1", "Ezekiel 28", "Psalms 77"),  # 268
    ("2 Samuel 22", "Galatians 2", "Ezekiel 29", "Psalms 78:1-37"),  # 269
    ("2 Samuel 23", "Galatians 3", "Ezekiel 30", "Psalms 78:38-72"),  # 270
    ("2 Samuel 24", "Galatians 4", "Ezekiel 31", "Psalms 79"),  # 271
    ("1 Kings 1", "Galatians 5", "Ezekiel 32", "Psalms 80"),  # 272
    ("1 Kings 2", "Galatians 6", "Ezekiel 33", "Psalms 81-82"),  # 273
    ("1 Kings 3", "Ephesians 1", "Ezekiel 34", "Psalms 83-84"),  # 274
    ("1 Kings 4-5", "Ephesians 2", "Ezekiel 35", "Psalms 85"),  # 275
    ("1 Kings 6", "Ephesians 3", "Ezekiel 36", "Psalms 86"),  # 276
    ("1 Kings 7", "Ephesians 4", "Ezekiel 37", "Psalms 87-88"),  # 277
    ("1 Kings 8", "Ephesians 5", "Ezekiel 38", "Psalms 89"),  # 278
    ("1 Kings 9", "Ephesians 6", "Ezekiel 39", "Psalms 90"),  # 279
    ("1 Kings 10", "Philippians 1", "Ezekiel 40", "Psalms 91"),  # 280
    ("1 Kings 11", "Philippians 2", "Ezekiel 41", "Psalms 92-93"),  # 281
    ("1 Kings 12", "Philippians 3", "Ezekiel 42", "Psalms 94"),  # 282
    ("1 Kings 13", "Philippians 4", "Ezekiel 43", "Psalms 95-96"),  # 283
    ("1 Kings 14", "Colossians 1", "Ezekiel 44", "Psalms 97-98"),  # 284
    ("1 Kings 15", "Colossians 2", "Ezekiel 45", "Psalms 99-101"),  # 285
    ("1 Kings 16", "Colossians 3", "Ezekiel 46", "Psalms 102"),  # 286
    ("1 Kings 17", "Colossians 4", "Ezekiel 47", "Psalms 103"),  # 287
    ("1 Kings 18", "1 Thessalonians 1", "Ezekiel 48", "Psalms 104"),  # 288
    ("1 Kings 19", "1 Thessalonians 2", "Daniel 1", "Psalms 105"),  # 289
    ("1 Kings 20", "1 Thessalonians 3", "Daniel 2", "Psalms 106"),  # 290
    ("1 Kings 21", "1 Thessalonians 4", "Daniel 3", "Psalms 107"),  # 291
    ("1 Kings 22", "1 Thessalonians 5", "Daniel 4", "Psalms 108-109"),  # 292
    ("2 Kings 1", "2 Thessalonians 1", "Daniel 5", "Psalms 110-111"),  # 293
    ("2 Kings 2", "2 Thessalonians 2", "Daniel 6", "Psalms 112-113"),  # 294
    ("2 Kings 3", "2 Thessalonians 3", "Daniel 7", "Psalms 114-115"),  # 295
    ("2 Kings 4", "1 Timothy 1", "Daniel 8", "Psalms 116"),  # 296
    ("2 Kings 5", "1 Timothy 2", "Daniel 9", "Psalms 117-118"),  # 297
    ("2 Kings 6", "1 Timothy 3", "Daniel 10", "Psalms 119:1-24"),  # 298
    ("2 Kings 7", "1 Timothy 4", "Daniel 11", "Psalms 119:25-48"),  # 299
    ("2 Kings 8", "1 Timothy 5", "Daniel 12", "Psalms 119:49-72"),  # 300
    ("2 Kings 9", "1 Timothy 6", "Hosea 1", "Psalms 119:73-96"),  # 301
    ("2 Kings 10", "2 Timothy 1", "Hosea 2", "Psalms 119:97-120"),  # 302
    ("2 Kings 11-12", "2 Timothy 2", "Hosea 3-4", "Psalms 119:121-144"),  # 303
    ("2 Kings 13", "2 Timothy 3", "Hosea 5-6", "Psalms 119:145-176"),  # 304
    ("2 Kings 14", "2 Timothy 4", "Hosea 7", "Psalms 120-122"),  # 305
    ("2 Kings 15", "Titus 1", "Hosea 8", "Psalms 123-125"),  # 306
    ("2 Kings 16", "Titus 2", "Hosea 9", "Psalms 126-128"),  # 307
    ("2 Kings 17", "Titus 3", "Hosea 10", "Psalms 129-131"),  # 308
    ("2 Kings 18", "Philemon 1", "Hosea 11", "Psalms 132-134"),  # 309
    ("2 Kings 19", "Hebrews 1", "Hosea 12", "Psalms 135-136"),  # 310
    ("2 Kings 20", "Hebrews 2", "Hosea 13", "Psalms 137-138"),  # 311
    ("2 Kings 21", "Hebrews 3", "Hosea 14", "Psalms 139"),  # 312
    ("2 Kings 22", "Hebrews 4", "Joel 1", "Psalms 140-141"),  # 313
    ("2 Kings 23", "Hebrews 5", "Joel 2", "Psalms 142"),  # 314
    ("2 Kings 24", "Hebrews 6", "Joel 3", "Psalms 143"),  # 315
    ("2 Kings 25", "Hebrews 7", "Amos 1", "Psalms 144"),  # 316
    ("1 Chronicles 1-2", "Hebrews 8", "Amos 2", "Psalms 145"),  # 317
    ("1 Chronicles 3-4", "Hebrews 9", "Amos 3", "Psalms 146-147"),  # 318
    ("1 Chronicles 5-6", "Hebrews 10", "Amos 4", "Psalms 148-150"),  # 319
    ("1 Chronicles 7-8", "Hebrews 11", "Amos 5", "Luke 1:1-38"),  # 320
    ("1 Chronicles 9-10", "Hebrews 12", "Amos 6", "Luke 1:39-80"),  # 321
    ("1 Chronicles 11-12", "Hebrews 13", "Amos 7", "Luke 2"),  # 322
    ("1 Chronicles 13-14", "James 1", "Amos 8", "Luke 3"),  # 323
    ("1 Chronicles 15", "James 2", "Amos 9", "Luke 4"),  # 324
    ("1 Chronicles 16", "James 3", "Obadiah 1", "Luke 5"),  # 325
    ("1 Chronicles 17", "James 4", "Jonah 1", "Luke 6"),  # 326
    ("1 Chronicles 18", "James 5", "Jonah 2", "Luke 7"),  # 327
    ("1 Chronicles 19-20", "1 Peter 1", "Jonah 3", "Luke 8"),  # 328
    ("1 Chronicles 21", "1 Peter 2", "Jonah 4", "Luke 9"),  # 329
    ("1 Chronicles 22", "1 Peter 3", "Micah 1", "Luke 10"),  # 330
    ("1 Chronicles 23", "1 Peter 4", "Micah 2", "Luke 11"),  # 331
    ("1 Chronicles 24-25", "1 Peter 5", "Micah 3", "Luke 12"),  # 332
    ("1 Chronicles 26-27", "2 Peter 1", "Micah 4", "Luke 13"),  # 333
    ("1 Chronicles 28", "2 Peter 2", "Micah 5", "Luke 14"),  # 334
    ("1 Chronicles 29", "2 Peter 3", "Micah 6", "Luke 15"),  # 335
    ("2 Chronicles 1", "1 John 1", "Micah 7", "Luke 16"),  # 336
    ("2 Chronicles 2", "1 John 2", "Nahum 1", "Luke 17"),  # 337
    ("2 Chronicles 3-4", "1 John 3", "Nahum 2", "Luke 18"),  # 338
    ("2 Chronicles 5:1-6:11", "1 John 4", "Nahum 3", "Luke 19"),  # 339
    ("2 Chronicles 6:12-42", "1 John 5", "Habakkuk 1", "Luke 20"),  # 340
    ("2 Chronicles 7", "2 John 1", "Habakkuk 2", "Luke 21"),  # 341
    ("2 Chronicles 8", "3 John 1", "Habakkuk 3", "Luke 22"),  # 342
    ("2 Chronicles 9", "Jude 1", "Zephaniah 1", "Luke 23"),  # 343
    ("2 Chronicles 10", "Revelation 1", "Zephaniah 2", "Luke 24"),  # 344
    ("2 Chronicles 11-12", "Revelation 2", "Zephaniah 3", "John 1"),  # 345
    ("2 Chronicles 13", "Revelation 3", "Haggai 1", "John 2"),  # 346
    ("2 Chronicles 14-15", "Revelation 4", "Haggai 2", "John 3"),  # 347
    ("2 Chronicles 16", "Revelation 5", "Zechariah 1", "John 4"),  # 348
    ("2 Chronicles 17", "Revelation 6", "Zechariah 2", "John 5"),  # 349
    ("2 Chronicles 18", "Revelation 7", "Zechariah 3", "John 6"),  # 350
    ("2 Chronicles 19-20", "Revelation 8", "Zechariah 4", "John 7"),  # 351
    ("2 Chronicles 21", "Revelation 9", "Zechariah 5", "John 8"),  # 352
    ("2 Chronicles 22-23", "Revelation 10", "Zechariah 6", "John 9"),  # 353
    ("2 Chronicles 24", "Revelation 11", "Zechariah 7", "John 10"),  # 354
    ("2 Chronicles 25", "Revelation 12", "Zechariah 8", "John 11"),  # 355
    ("2 Chronicles 26", "Revelation 13", "Zechariah 9", "John 12"),  # 356
    ("2 Chronicles 27-28", "Revelation 14", "Zechariah 10", "John 13"),  # 357
    ("2 Chronicles 29", "Revelation 15", "Zechariah 11", "John 14"),  # 358
    ("2 Chronicles 30", "Revelation 16", "Zechariah 12:1-13:1", "John 15"),  # 359
    ("2 Chronicles 31", "Revelation 17", "Zechariah 13:2-9", "John 16"),  # 360
    ("2 Chronicles 32", "Revelation 18", "Zechariah 14", "John 17"),  # 361
    ("2 Chronicles 33", "Revelation 19", "Malachi 1", "John 18"),  # 362
    ("2 Chronicles 34", "Revelation 20", "Malachi 2", "John 19"),  # 363
    ("2 Chronicles 35", "Revelation 21", "Malachi 3", "John 20"),  # 364
    ("2 Chronicles 36", "Revelation 22", "Malachi 4", "John 21"),  # 365
]
assert len(MCHEYNE_EN) == 365

MC_COLS = ["가정 1", "가정 2", "개인 1", "개인 2"]


def nverses(b, c):
    return rd.BOOKS[b - 1]["verses"][c - 1]


def parse(ref):
    """영문 범위 → 조각 목록 [(책, 시작장, 시작절, 끝장, 끝절)]. 절이 없으면 0(장 전체)."""
    m = re.match(r"^(.*?) (\d[\d:,\- ]*)$", ref)
    b = EN2I[m.group(1)]
    out = []
    for part in m.group(2).split(","):
        part = part.strip()
        if re.fullmatch(r"\d+", part):
            c = int(part)
            out.append((b, c, 0, c, 0))
        elif re.fullmatch(r"\d+-\d+", part):
            a, z = map(int, part.split("-"))
            out.append((b, a, 0, z, 0))
        elif re.fullmatch(r"\d+:\d+-\d+:\d+", part):
            x, y = part.split("-")
            c1, v1 = map(int, x.split(":"))
            c2, v2 = map(int, y.split(":"))
            out.append((b, c1, v1, c2, v2))
        elif re.fullmatch(r"\d+:\d+-\d+", part):
            x, v2 = part.split("-")
            c1, v1 = map(int, x.split(":"))
            out.append((b, c1, v1, c1, int(v2)))
        else:
            raise ValueError(ref)
    # 장 전체와 같은 절 범위는 장 단위로 바꾼다 (1:1 시작, 마지막 절 끝)
    norm = []
    for (b, c1, v1, c2, v2) in out:
        if v1 == 1 and v2 == nverses(b, c2):
            v1 = v2 = 0
        if v1 and not v2:
            raise ValueError(ref)
        assert c2 <= rd.BOOKS[b - 1]["ch"], ref
        if v2:
            assert v2 <= nverses(b, c2), (ref, "개역한글 절 수", nverses(b, c2))
        norm.append((b, c1, v1, c2, v2))
    return norm


def unit(b):
    return "편" if b == 19 else "장"


def label(pieces):
    """조각 목록 → '창세기 9–10장', '출애굽기 11:1–12:21', '예레미야 36, 45장'."""
    b = pieces[0][0]
    nm = KO_BOOKS[b - 1]
    if rd.BOOKS[b - 1]["ch"] == 1:
        return nm
    if all(p[2] == 0 for p in pieces):
        chs = []
        for p in pieces:
            chs.append(f"{p[1]}" if p[1] == p[3] else f"{p[1]}–{p[3]}")
        return f"{nm} {', '.join(chs)}{unit(b)}"
    parts = []
    for (_, c1, v1, c2, v2) in pieces:
        if not v1:
            parts.append(f"{c1}{unit(b)}" if c1 == c2 else f"{c1}–{c2}{unit(b)}")
        elif c1 == c2:
            parts.append(f"{c1}:{v1}–{v2}")
        else:
            parts.append(f"{c1}:{v1}–{c2}:{v2}")
    return f"{nm} {', '.join(parts)}"


def link(pieces):
    """첫 조각의 첫 장을 /bible/ 로 연다. 한 장 안의 절 범위면 그 절을 표시한다."""
    b, c1, v1, c2, v2 = pieces[0]
    q = f"/bible/?b={KO_BOOKS[b - 1]}&c={c1}"
    if v1 and c1 == c2:
        q += f"&vf={v1}&vt={v2}"
    elif v1 > 1:
        q += f"&vf={v1}&vt={nverses(b, c1)}"
    return q


MCHEYNE = [[(label(parse(r)), link(parse(r))) for r in day] for day in MCHEYNE_EN]


def mcheyne_coverage():
    """검사용: 장마다 몇 번 읽는지 (구약 1번, 신약·시편 2번이어야 함)."""
    from collections import Counter
    cnt = Counter()
    for day in MCHEYNE_EN:
        for r in day:
            for (b, c1, v1, c2, v2) in parse(r):
                for c in range(c1, c2 + 1):
                    cnt[(b, c)] += 1
    return cnt


# ---------------------------------------------------------------- 절 수 균형 분배 (90일, 신약)
def balanced(first, last, days):
    """전체 순서 장 인덱스 first..last 를 days 일에 절 수가 고르게 나눈다. 장을 자르지 않는다. [(s,e), ...]"""
    ch = rd.CHAPTERS[first:last + 1]
    vs = [rd.BOOKS[b - 1]["verses"][c - 1] for (b, c) in ch]
    cum, s = [], 0
    for v in vs:
        s += v
        cum.append(s)
    total, n = s, len(ch)
    ends, prev = [], -1
    for d in range(1, days + 1):
        target = d * total / days
        best = min(range(n), key=lambda k: abs(cum[k] - target))
        best = max(best, prev + 1)
        best = min(best, n - 1 - (days - d))
        ends.append(best)
        prev = best
    ends[-1] = n - 1
    out, s0 = [], 0
    for e in ends:
        out.append((first + s0, first + e))
        s0 = e + 1
    return out


def chlink(k):
    b, c = rd.CHAPTERS[k]
    return f"/bible/?b={KO_BOOKS[b - 1]}&c={c}"


def chlabel(s, e):
    """rd.label 과 같지만 시편은 '편'으로 쓴다."""
    return re.sub(r"(시편 [\d–]+)장", r"\1편", rd.label(s, e))


def range_verses(s, e):
    return sum(rd.BOOKS[rd.CHAPTERS[k][0] - 1]["verses"][rd.CHAPTERS[k][1] - 1] for k in range(s, e + 1))


NT_FIRST = rd.OFFSET[40]
PLAN90 = [(chlabel(s, e), chlink(s), e - s + 1, range_verses(s, e)) for (s, e) in balanced(0, rd.TOTAL_CH - 1, 90)]
NT_DAYS = rd.TOTAL_CH - NT_FIRST          # 260장 → 하루 1장
PLAN_NT = [(chlabel(k, k), chlink(k), 1, range_verses(k, k)) for k in range(NT_FIRST, rd.TOTAL_CH)]


if __name__ == "__main__":
    cov = mcheyne_coverage()
    miss = [(KO_BOOKS[b - 1], c) for b in range(1, 67) for c in range(1, rd.BOOKS[b - 1]["ch"] + 1) if (b, c) not in cov]
    twice = sorted({KO_BOOKS[b - 1] for (b, c), n in cov.items() if n >= 2})
    print("맥체인: 빠진 장", miss[:10], len(miss), "/ 두 번 읽는 책", len(twice), twice[:5], "...")
    print("맥체인 1일", MCHEYNE[0], "\n46일", MCHEYNE[45], "\n59일", MCHEYNE[58], "\n220일", MCHEYNE[219])
    print("90일:", PLAN90[0], PLAN90[44], PLAN90[-1], "하루 절 min/max", min(p[3] for p in PLAN90), max(p[3] for p in PLAN90))
    print("신약:", NT_DAYS, PLAN_NT[0], PLAN_NT[-1])
