# LH compiler generated file
# Source	D:\Table\LH\build_dev_artifacts\thesis\projects\LevelingLoop\build_output\configuration\generations\d6260551-21de-410f-84bc-f7263eb1f180\.compiler_staging\LevelingLoop_assembled.lh
# GeneratedAt	2026-12-09T15:50:56
# Columns	address	kind	symbol	data_type	size	parameter
0	function_block	_system_	System	38	
	constructor_parameter	_system_	INT	2	Author
	constructor_parameter	_system_	INT	2	Config
	constructor_parameter	_system_	INT	2	Date
	constructor_parameter	_system_	INT	2	Version
	constructor_parameter	_system_	INT	2	CycleTime
38	function_block	ai_cylinder	DrvAI	32	
	constructor_parameter	ai_cylinder	INT	2	NumChannels
	constructor_parameter	ai_cylinder	INT	2	InputNum
	constructor_parameter	ai_cylinder	INT	2	DivisionNum
70	function_block	pid_level	PID	64	
	constructor_parameter	pid_level	REAL	4	Setpoint
	constructor_parameter	pid_level	REAL	4	Feedback
	constructor_parameter	pid_level	REAL	4	Kp
	constructor_parameter	pid_level	REAL	4	Ki
	constructor_parameter	pid_level	REAL	4	Kd
	constructor_parameter	pid_level	REAL	4	OutMax
	constructor_parameter	pid_level	REAL	4	OutMin
	constructor_parameter	pid_level	INT	2	SampleTime
	constructor_parameter	pid_level	BOOL	1	Enable
	constructor_parameter	pid_level	BOOL	1	Reset
134	function_block	ao_servo	DrvAO	32	
	constructor_parameter	ao_servo	INT	2	channel
	constructor_parameter	ao_servo	REAL	4	value
168	variable	CylinderPos	INT	2	
170	variable	ErrPos	INT	2	
166	variable	LevelingRef	INT	2	
172	variable	ServoCmd	INT	2	
