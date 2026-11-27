{
	"patcher": {
		"fileversion": 1,
		"appversion": {
			"major": 9,
			"minor": 0,
			"revision": 8,
			"architecture": "x64",
			"modernui": 1
		},
		"classnamespace": "box",
		"rect": [
			60.0,
			80.0,
			980.0,
			820.0
		],
		"openrect": [
			0.0,
			0.0,
			330.0,
			169.0
		],
		"bglocked": 0,
		"openinpresentation": 1,
		"default_fontsize": 10.0,
		"default_fontface": 0,
		"default_fontname": "Arial Bold",
		"gridonopen": 1,
		"gridsize": [
			8.0,
			8.0
		],
		"gridsnaponopen": 1,
		"objectsnaponopen": 1,
		"statusbarvisible": 2,
		"toolbarvisible": 1,
		"lefttoolbarpinned": 0,
		"toptoolbarpinned": 0,
		"righttoolbarpinned": 0,
		"bottomtoolbarpinned": 0,
		"toolbars_unpinned_last_save": 0,
		"tallnewobj": 0,
		"boxanimatetime": 500,
		"enablehscroll": 1,
		"enablevscroll": 1,
		"devicewidth": 330.0,
		"description": "SYNC DELAY: tempo-synced stereo delay, 100% wet, no feedback",
		"digest": "",
		"tags": "",
		"style": "",
		"subpatcher_template": "",
		"boxes": [
			{
				"box": {
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"background": 1,
					"mode": 0,
					"bgcolor": [
						0.11,
						0.115,
						0.125,
						1.0
					],
					"border": 0,
					"rounded": 0,
					"patching_rect": [
						700.0,
						10.0,
						60.0,
						30.0
					],
					"presentation": 1,
					"presentation_rect": [
						0.0,
						0.0,
						330.0,
						169.0
					],
					"ignoreclick": 1,
					"id": "obj-1"
				}
			},
			{
				"box": {
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"background": 1,
					"mode": 0,
					"bgcolor": [
						0.04,
						0.05,
						0.06,
						1.0
					],
					"border": 1,
					"bordercolor": [
						0.25,
						0.27,
						0.3,
						1.0
					],
					"rounded": 6,
					"patching_rect": [
						770.0,
						10.0,
						60.0,
						30.0
					],
					"presentation": 1,
					"presentation_rect": [
						134.0,
						26.0,
						188.0,
						134.0
					],
					"ignoreclick": 1,
					"id": "obj-2"
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "comment",
					"text": "SYNC DELAY",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						700.0,
						50.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						4.0,
						120.0,
						20.0
					],
					"fontsize": 13.0,
					"fontface": 1,
					"textcolor": [
						0.62,
						0.64,
						0.67,
						1.0
					],
					"fontname": "Arial Bold"
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "comment",
					"text": "100% WET",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						700.0,
						75.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						234.0,
						4.0,
						88.0,
						20.0
					],
					"fontsize": 12.0,
					"fontface": 1,
					"textcolor": [
						1.0,
						0.66,
						0.16,
						1.0
					],
					"textjustification": 2,
					"fontname": "Arial Bold"
				}
			},
			{
				"box": {
					"maxclass": "live.dial",
					"varname": "Division",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"patching_rect": [
						20.0,
						300.0,
						110.0,
						120.0
					],
					"presentation": 1,
					"presentation_rect": [
						10.0,
						28.0,
						116.0,
						132.0
					],
					"showname": 0,
					"fontsize": 13.0,
					"activedialcolor": [
						1.0,
						0.66,
						0.16,
						1.0
					],
					"activeneedlecolor": [
						1.0,
						0.66,
						0.16,
						1.0
					],
					"annotation": "Tempo-synced note division (25 positions).",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Division",
							"parameter_shortname": "Division",
							"parameter_type": 2,
							"parameter_enum": [
								"1/1",
								"1/2",
								"1/2 Dotted",
								"1/2 Triplet",
								"1/4",
								"1/4 Dotted",
								"1/4 Triplet",
								"1/8",
								"1/8 Dotted",
								"1/8 Triplet",
								"1/16",
								"1/16 Dotted",
								"1/16 Triplet",
								"1/32",
								"1/32 Dotted",
								"1/32 Triplet",
								"1/64",
								"1/64 Dotted",
								"1/64 Triplet",
								"1/128",
								"1/128 Dotted",
								"1/128 Triplet",
								"1/256",
								"1/256 Dotted",
								"1/256 Triplet"
							],
							"parameter_mmin": 0.0,
							"parameter_mmax": 24.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								4
							],
							"parameter_modmode": 0
						}
					},
					"id": "obj-5"
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "comment",
					"text": "1/4",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						520.0,
						520.0,
						120.0,
						40.0
					],
					"presentation": 1,
					"presentation_rect": [
						140.0,
						30.0,
						176.0,
						44.0
					],
					"fontsize": 32.0,
					"fontface": 1,
					"textcolor": [
						0.45,
						0.86,
						1.0,
						1.0
					],
					"textjustification": 1,
					"fontname": "Arial Bold",
					"varname": "sd_disp_div"
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "comment",
					"text": "NORMAL",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						520.0,
						570.0,
						120.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						140.0,
						76.0,
						176.0,
						20.0
					],
					"fontsize": 12.0,
					"fontface": 1,
					"textcolor": [
						1.0,
						0.66,
						0.16,
						1.0
					],
					"textjustification": 1,
					"fontname": "Arial Bold",
					"varname": "sd_disp_type"
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "comment",
					"text": "--- ms",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						520.0,
						600.0,
						140.0,
						26.0
					],
					"presentation": 1,
					"presentation_rect": [
						140.0,
						100.0,
						176.0,
						26.0
					],
					"fontsize": 18.0,
					"fontface": 1,
					"textcolor": [
						0.92,
						0.93,
						0.95,
						1.0
					],
					"textjustification": 1,
					"fontname": "Arial Bold",
					"varname": "sd_disp_ms"
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "comment",
					"text": "--- BPM",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						520.0,
						640.0,
						140.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						140.0,
						132.0,
						176.0,
						20.0
					],
					"fontsize": 11.0,
					"textcolor": [
						0.62,
						0.64,
						0.67,
						1.0
					],
					"textjustification": 1,
					"fontname": "Arial",
					"varname": "sd_disp_bpm"
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "comment",
					"text": "LIVE API: live_set tempo",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						20.0,
						10.0,
						200.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "live.thisdevice",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"bang",
						"int",
						"int"
					],
					"patching_rect": [
						20.0,
						35.0,
						90.0,
						22.0
					],
					"varname": "sd_thisdev"
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"text": "t b b b",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"bang",
						"bang",
						"bang"
					],
					"patching_rect": [
						20.0,
						65.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "message",
					"text": "path live_set",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						100.0,
						95.0,
						90.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "newobj",
					"text": "live.path",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						""
					],
					"patching_rect": [
						100.0,
						125.0,
						80.0,
						22.0
					],
					"saved_object_attributes": {
						"_persistence": 0
					},
					"varname": "sd_path"
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "newobj",
					"text": "live.observer tempo",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"patching_rect": [
						140.0,
						160.0,
						120.0,
						22.0
					],
					"saved_object_attributes": {
						"_persistence": 0
					},
					"varname": "sd_observer"
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "newobj",
					"text": "deferlow",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						125.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "message",
					"text": "get tempo",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						160.0,
						70.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "newobj",
					"text": "live.object",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						195.0,
						80.0,
						22.0
					],
					"saved_object_attributes": {
						"_persistence": 0
					},
					"varname": "sd_liveobject"
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "newobj",
					"text": "route tempo",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"patching_rect": [
						20.0,
						225.0,
						80.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "newobj",
					"text": "split 20. 999.",
					"numinlets": 3,
					"numoutlets": 2,
					"outlettype": [
						"float",
						"float"
					],
					"patching_rect": [
						140.0,
						225.0,
						100.0,
						22.0
					],
					"varname": "sd_split_bpm"
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "comment",
					"text": "MATH: delay_ms = 60000*N / (D*BPM)",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						20.0,
						270.0,
						260.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "newobj",
					"text": "t b f f b",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": [
						"bang",
						"float",
						"float",
						"bang"
					],
					"patching_rect": [
						140.0,
						260.0,
						90.0,
						22.0
					],
					"varname": "sd_tbpm"
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "message",
					"text": "1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						300.0,
						290.0,
						30.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "newobj",
					"text": "sprintf symout %.2f BPM",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						520.0,
						260.0,
						150.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						520.0,
						290.0,
						80.0,
						22.0
					],
					"varname": "sd_pre_bpm"
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "newobj",
					"text": "coll",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": [
						"",
						"",
						"",
						""
					],
					"patching_rect": [
						20.0,
						440.0,
						60.0,
						22.0
					],
					"saved_object_attributes": {
						"embed": 1,
						"precision": 6
					},
					"coll_data": {
						"count": 25,
						"data": [
							{
								"key": 0,
								"value": [
									4,
									1,
									"1/1",
									"NORMAL"
								]
							},
							{
								"key": 1,
								"value": [
									2,
									1,
									"1/2",
									"NORMAL"
								]
							},
							{
								"key": 2,
								"value": [
									3,
									1,
									"1/2",
									"DOTTED"
								]
							},
							{
								"key": 3,
								"value": [
									4,
									3,
									"1/2",
									"TRIPLET"
								]
							},
							{
								"key": 4,
								"value": [
									2,
									2,
									"1/4",
									"NORMAL"
								]
							},
							{
								"key": 5,
								"value": [
									3,
									2,
									"1/4",
									"DOTTED"
								]
							},
							{
								"key": 6,
								"value": [
									4,
									6,
									"1/4",
									"TRIPLET"
								]
							},
							{
								"key": 7,
								"value": [
									2,
									4,
									"1/8",
									"NORMAL"
								]
							},
							{
								"key": 8,
								"value": [
									3,
									4,
									"1/8",
									"DOTTED"
								]
							},
							{
								"key": 9,
								"value": [
									4,
									12,
									"1/8",
									"TRIPLET"
								]
							},
							{
								"key": 10,
								"value": [
									2,
									8,
									"1/16",
									"NORMAL"
								]
							},
							{
								"key": 11,
								"value": [
									3,
									8,
									"1/16",
									"DOTTED"
								]
							},
							{
								"key": 12,
								"value": [
									4,
									24,
									"1/16",
									"TRIPLET"
								]
							},
							{
								"key": 13,
								"value": [
									2,
									16,
									"1/32",
									"NORMAL"
								]
							},
							{
								"key": 14,
								"value": [
									3,
									16,
									"1/32",
									"DOTTED"
								]
							},
							{
								"key": 15,
								"value": [
									4,
									48,
									"1/32",
									"TRIPLET"
								]
							},
							{
								"key": 16,
								"value": [
									2,
									32,
									"1/64",
									"NORMAL"
								]
							},
							{
								"key": 17,
								"value": [
									3,
									32,
									"1/64",
									"DOTTED"
								]
							},
							{
								"key": 18,
								"value": [
									4,
									96,
									"1/64",
									"TRIPLET"
								]
							},
							{
								"key": 19,
								"value": [
									2,
									64,
									"1/128",
									"NORMAL"
								]
							},
							{
								"key": 20,
								"value": [
									3,
									64,
									"1/128",
									"DOTTED"
								]
							},
							{
								"key": 21,
								"value": [
									4,
									192,
									"1/128",
									"TRIPLET"
								]
							},
							{
								"key": 22,
								"value": [
									2,
									128,
									"1/256",
									"NORMAL"
								]
							},
							{
								"key": 23,
								"value": [
									3,
									128,
									"1/256",
									"DOTTED"
								]
							},
							{
								"key": 24,
								"value": [
									4,
									384,
									"1/256",
									"TRIPLET"
								]
							}
						]
					},
					"varname": "sd_coll"
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "newobj",
					"text": "unpack 0 0 s s",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": [
						"int",
						"int",
						"",
						""
					],
					"patching_rect": [
						20.0,
						470.0,
						160.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						520.0,
						490.0,
						80.0,
						22.0
					],
					"varname": "sd_pre_div"
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						620.0,
						490.0,
						80.0,
						22.0
					],
					"varname": "sd_pre_type"
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "newobj",
					"text": "pack 2 2 0.",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						510.0,
						160.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "newobj",
					"text": "gate 1 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						540.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "newobj",
					"text": "unpack 0 0 0.",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"int",
						"int",
						"float"
					],
					"patching_rect": [
						20.0,
						570.0,
						160.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "newobj",
					"text": "* 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"patching_rect": [
						100.0,
						605.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "newobj",
					"text": "* 60000.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"patching_rect": [
						20.0,
						605.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "newobj",
					"text": "/ 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"patching_rect": [
						20.0,
						640.0,
						100.0,
						22.0
					],
					"varname": "sd_div"
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "newobj",
					"text": "split 0.1 12500.",
					"numinlets": 3,
					"numoutlets": 2,
					"outlettype": [
						"float",
						"float"
					],
					"patching_rect": [
						20.0,
						670.0,
						110.0,
						22.0
					],
					"varname": "sd_split_ms"
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "newobj",
					"text": "t f f",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"float",
						"float"
					],
					"patching_rect": [
						20.0,
						700.0,
						50.0,
						22.0
					],
					"varname": "sd_t_ms"
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "newobj",
					"text": "sprintf symout %.3f ms",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						520.0,
						700.0,
						140.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						520.0,
						730.0,
						80.0,
						22.0
					],
					"varname": "sd_pre_ms"
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "comment",
					"text": "ENGINE: new time -> inactive head, 20 ms crossfade",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						20.0,
						760.0,
						330.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "newobj",
					"text": "change -1.",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"int",
						"int"
					],
					"patching_rect": [
						20.0,
						785.0,
						70.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "newobj",
					"text": "speedlim 40",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						815.0,
						70.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "newobj",
					"text": "t b b f",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"bang",
						"bang",
						"float"
					],
					"patching_rect": [
						20.0,
						845.0,
						70.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-44",
					"maxclass": "newobj",
					"text": "f",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"patching_rect": [
						200.0,
						935.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "newobj",
					"text": "counter 0 1",
					"numinlets": 5,
					"numoutlets": 4,
					"outlettype": [
						"int",
						"",
						"",
						"int"
					],
					"patching_rect": [
						100.0,
						875.0,
						80.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "newobj",
					"text": "t i b i",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"int",
						"bang",
						"int"
					],
					"patching_rect": [
						100.0,
						905.0,
						70.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-47",
					"maxclass": "newobj",
					"text": "+ 1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"patching_rect": [
						260.0,
						935.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-48",
					"maxclass": "newobj",
					"text": "gate 2",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"patching_rect": [
						200.0,
						965.0,
						70.0,
						22.0
					],
					"varname": "sd_gate2"
				}
			},
			{
				"box": {
					"id": "obj-49",
					"maxclass": "message",
					"text": "$1 20",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						100.0,
						935.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-50",
					"maxclass": "newobj",
					"text": "delay 60",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"patching_rect": [
						20.0,
						875.0,
						60.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-51",
					"maxclass": "message",
					"text": "1 20",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"patching_rect": [
						20.0,
						905.0,
						50.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-52",
					"maxclass": "newobj",
					"text": "sig~ 500.",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						200.0,
						995.0,
						70.0,
						22.0
					],
					"varname": "sd_sig_a"
				}
			},
			{
				"box": {
					"id": "obj-53",
					"maxclass": "newobj",
					"text": "sig~ 500.",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						280.0,
						995.0,
						70.0,
						22.0
					],
					"varname": "sd_sig_b"
				}
			},
			{
				"box": {
					"id": "obj-54",
					"maxclass": "newobj",
					"text": "line~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"bang"
					],
					"patching_rect": [
						100.0,
						995.0,
						50.0,
						22.0
					],
					"varname": "sd_line_x"
				}
			},
			{
				"box": {
					"id": "obj-55",
					"maxclass": "newobj",
					"text": "!-~ 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						100.0,
						1025.0,
						50.0,
						22.0
					],
					"varname": "sd_gain_a"
				}
			},
			{
				"box": {
					"id": "obj-56",
					"maxclass": "newobj",
					"text": "line~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"bang"
					],
					"patching_rect": [
						20.0,
						995.0,
						50.0,
						22.0
					],
					"varname": "sd_line_m"
				}
			},
			{
				"box": {
					"id": "obj-57",
					"maxclass": "comment",
					"text": "AUDIO: independent L and R, 100% wet, no feedback",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						420.0,
						760.0,
						300.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-58",
					"maxclass": "newobj",
					"text": "plugin~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"patching_rect": [
						420.0,
						785.0,
						160.0,
						22.0
					],
					"varname": "sd_plugin"
				}
			},
			{
				"box": {
					"id": "obj-59",
					"maxclass": "newobj",
					"text": "plugout~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"patching_rect": [
						420.0,
						1185.0,
						160.0,
						22.0
					],
					"varname": "sd_plugout"
				}
			},
			{
				"box": {
					"id": "obj-60",
					"maxclass": "newobj",
					"text": "gen~",
					"numinlets": 3,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"patching_rect": [
						420.0,
						1060.0,
						110.0,
						22.0
					],
					"patcher": {
						"fileversion": 1,
						"appversion": {
							"major": 9,
							"minor": 0,
							"revision": 8,
							"architecture": "x64",
							"modernui": 1
						},
						"classnamespace": "dsp.gen",
						"rect": [
							100.0,
							100.0,
							520.0,
							300.0
						],
						"bglocked": 0,
						"openinpresentation": 0,
						"default_fontsize": 12.0,
						"default_fontface": 0,
						"default_fontname": "Arial",
						"gridonopen": 1,
						"gridsize": [
							15.0,
							15.0
						],
						"gridsnaponopen": 1,
						"objectsnaponopen": 1,
						"statusbarvisible": 2,
						"toolbarvisible": 1,
						"boxes": [
							{
								"box": {
									"id": "obj-1",
									"maxclass": "newobj",
									"text": "in 1",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										20.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "newobj",
									"text": "in 2",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										120.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "newobj",
									"text": "in 3",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										220.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-4",
									"maxclass": "codebox",
									"code": "// SYNC DELAY: delay line with two read heads (A/B). No feedback, no dry.\r\n// in1 = audio, in2 = time A (ms), in3 = time B (ms)\r\nDelay dl(samplerate * 13);\r\n// read BEFORE write: read(n) returns the sample written n samples ago\r\nout1 = dl.read(mstosamps(in2) + 1, interp=\"cubic\");\r\nout2 = dl.read(mstosamps(in3) + 1, interp=\"cubic\");\r\ndl.write(in1);\r\n",
									"fontface": 0,
									"fontname": "Menlo",
									"fontsize": 12.0,
									"numinlets": 3,
									"numoutlets": 2,
									"outlettype": [
										"",
										""
									],
									"patching_rect": [
										20.0,
										60.0,
										460.0,
										150.0
									]
								}
							},
							{
								"box": {
									"id": "obj-5",
									"maxclass": "newobj",
									"text": "out 1",
									"numinlets": 1,
									"numoutlets": 0,
									"outlettype": [],
									"patching_rect": [
										20.0,
										230.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-6",
									"maxclass": "newobj",
									"text": "out 2",
									"numinlets": 1,
									"numoutlets": 0,
									"outlettype": [],
									"patching_rect": [
										220.0,
										230.0,
										40.0,
										22.0
									]
								}
							}
						],
						"lines": [
							{
								"patchline": {
									"source": [
										"obj-1",
										0
									],
									"destination": [
										"obj-4",
										0
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-2",
										0
									],
									"destination": [
										"obj-4",
										1
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-3",
										0
									],
									"destination": [
										"obj-4",
										2
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-4",
										0
									],
									"destination": [
										"obj-5",
										0
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-4",
										1
									],
									"destination": [
										"obj-6",
										0
									]
								}
							}
						]
					},
					"varname": "sd_delay_L"
				}
			},
			{
				"box": {
					"id": "obj-61",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						420.0,
						1095.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-62",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						480.0,
						1095.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-63",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						420.0,
						1135.0,
						40.0,
						22.0
					],
					"varname": "sd_master_L"
				}
			},
			{
				"box": {
					"id": "obj-64",
					"maxclass": "newobj",
					"text": "gen~",
					"numinlets": 3,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"patching_rect": [
						560.0,
						1060.0,
						110.0,
						22.0
					],
					"patcher": {
						"fileversion": 1,
						"appversion": {
							"major": 9,
							"minor": 0,
							"revision": 8,
							"architecture": "x64",
							"modernui": 1
						},
						"classnamespace": "dsp.gen",
						"rect": [
							100.0,
							100.0,
							520.0,
							300.0
						],
						"bglocked": 0,
						"openinpresentation": 0,
						"default_fontsize": 12.0,
						"default_fontface": 0,
						"default_fontname": "Arial",
						"gridonopen": 1,
						"gridsize": [
							15.0,
							15.0
						],
						"gridsnaponopen": 1,
						"objectsnaponopen": 1,
						"statusbarvisible": 2,
						"toolbarvisible": 1,
						"boxes": [
							{
								"box": {
									"id": "obj-1",
									"maxclass": "newobj",
									"text": "in 1",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										20.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "newobj",
									"text": "in 2",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										120.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "newobj",
									"text": "in 3",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"patching_rect": [
										220.0,
										20.0,
										30.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-4",
									"maxclass": "codebox",
									"code": "// SYNC DELAY: delay line with two read heads (A/B). No feedback, no dry.\r\n// in1 = audio, in2 = time A (ms), in3 = time B (ms)\r\nDelay dl(samplerate * 13);\r\n// read BEFORE write: read(n) returns the sample written n samples ago\r\nout1 = dl.read(mstosamps(in2) + 1, interp=\"cubic\");\r\nout2 = dl.read(mstosamps(in3) + 1, interp=\"cubic\");\r\ndl.write(in1);\r\n",
									"fontface": 0,
									"fontname": "Menlo",
									"fontsize": 12.0,
									"numinlets": 3,
									"numoutlets": 2,
									"outlettype": [
										"",
										""
									],
									"patching_rect": [
										20.0,
										60.0,
										460.0,
										150.0
									]
								}
							},
							{
								"box": {
									"id": "obj-5",
									"maxclass": "newobj",
									"text": "out 1",
									"numinlets": 1,
									"numoutlets": 0,
									"outlettype": [],
									"patching_rect": [
										20.0,
										230.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-6",
									"maxclass": "newobj",
									"text": "out 2",
									"numinlets": 1,
									"numoutlets": 0,
									"outlettype": [],
									"patching_rect": [
										220.0,
										230.0,
										40.0,
										22.0
									]
								}
							}
						],
						"lines": [
							{
								"patchline": {
									"source": [
										"obj-1",
										0
									],
									"destination": [
										"obj-4",
										0
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-2",
										0
									],
									"destination": [
										"obj-4",
										1
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-3",
										0
									],
									"destination": [
										"obj-4",
										2
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-4",
										0
									],
									"destination": [
										"obj-5",
										0
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-4",
										1
									],
									"destination": [
										"obj-6",
										0
									]
								}
							}
						]
					},
					"varname": "sd_delay_R"
				}
			},
			{
				"box": {
					"id": "obj-65",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						560.0,
						1095.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-66",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						620.0,
						1095.0,
						40.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-67",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"patching_rect": [
						560.0,
						1135.0,
						40.0,
						22.0
					],
					"varname": "sd_master_R"
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"obj-11",
						0
					],
					"destination": [
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-12",
						2
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						0
					],
					"destination": [
						"obj-14",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-14",
						1
					],
					"destination": [
						"obj-15",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-14",
						0
					],
					"destination": [
						"obj-18",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-12",
						1
					],
					"destination": [
						"obj-5",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-12",
						0
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-16",
						0
					],
					"destination": [
						"obj-17",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-17",
						0
					],
					"destination": [
						"obj-18",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-18",
						0
					],
					"destination": [
						"obj-19",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-19",
						0
					],
					"destination": [
						"obj-20",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-15",
						0
					],
					"destination": [
						"obj-20",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						0
					],
					"destination": [
						"obj-22",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						3
					],
					"destination": [
						"obj-23",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-23",
						0
					],
					"destination": [
						"obj-31",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						2
					],
					"destination": [
						"obj-24",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-24",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						0
					],
					"destination": [
						"obj-9",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						1
					],
					"destination": [
						"obj-30",
						2
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-5",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-26",
						0
					],
					"destination": [
						"obj-27",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						3
					],
					"destination": [
						"obj-29",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-29",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						2
					],
					"destination": [
						"obj-28",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-28",
						0
					],
					"destination": [
						"obj-6",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						1
					],
					"destination": [
						"obj-30",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-30",
						0
					],
					"destination": [
						"obj-31",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-31",
						0
					],
					"destination": [
						"obj-32",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						2
					],
					"destination": [
						"obj-33",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						1
					],
					"destination": [
						"obj-33",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-33",
						0
					],
					"destination": [
						"obj-35",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						0
					],
					"destination": [
						"obj-34",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-34",
						0
					],
					"destination": [
						"obj-35",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-35",
						0
					],
					"destination": [
						"obj-36",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-36",
						0
					],
					"destination": [
						"obj-37",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-37",
						1
					],
					"destination": [
						"obj-38",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						0
					],
					"destination": [
						"obj-39",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-39",
						0
					],
					"destination": [
						"obj-8",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-37",
						0
					],
					"destination": [
						"obj-41",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						0
					],
					"destination": [
						"obj-42",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-42",
						0
					],
					"destination": [
						"obj-43",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-43",
						2
					],
					"destination": [
						"obj-44",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-43",
						1
					],
					"destination": [
						"obj-45",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-43",
						0
					],
					"destination": [
						"obj-50",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-50",
						0
					],
					"destination": [
						"obj-51",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-51",
						0
					],
					"destination": [
						"obj-56",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-45",
						0
					],
					"destination": [
						"obj-46",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-46",
						2
					],
					"destination": [
						"obj-47",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-47",
						0
					],
					"destination": [
						"obj-48",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-46",
						1
					],
					"destination": [
						"obj-44",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
						0
					],
					"destination": [
						"obj-48",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						0
					],
					"destination": [
						"obj-52",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						1
					],
					"destination": [
						"obj-53",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-46",
						0
					],
					"destination": [
						"obj-49",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-49",
						0
					],
					"destination": [
						"obj-54",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-55",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-58",
						0
					],
					"destination": [
						"obj-60",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-52",
						0
					],
					"destination": [
						"obj-60",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-60",
						2
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-60",
						0
					],
					"destination": [
						"obj-61",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-55",
						0
					],
					"destination": [
						"obj-61",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-60",
						1
					],
					"destination": [
						"obj-62",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-62",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-61",
						0
					],
					"destination": [
						"obj-63",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						0
					],
					"destination": [
						"obj-63",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
					],
					"destination": [
						"obj-63",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-63",
						0
					],
					"destination": [
						"obj-59",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-58",
						1
					],
					"destination": [
						"obj-64",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-52",
						0
					],
					"destination": [
						"obj-64",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-64",
						2
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-64",
						0
					],
					"destination": [
						"obj-65",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-55",
						0
					],
					"destination": [
						"obj-65",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-64",
						1
					],
					"destination": [
						"obj-66",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-66",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						0
					],
					"destination": [
						"obj-67",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-66",
						0
					],
					"destination": [
						"obj-67",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
					],
					"destination": [
						"obj-67",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-67",
						0
					],
					"destination": [
						"obj-59",
						1
					]
				}
			}
		],
		"parameters": {
			"obj-5": [
				"Division",
				"Division",
				0
			],
			"inherited_shortname": 1
		},
		"dependency_cache": [],
		"latency": 0,
		"autosave": 0
	}
}
