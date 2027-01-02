	.section .ewram, "aw", %progbits

EventScript_TestRunner_Dynamic1::
	goto 0 @ NOTE: '0' overwritten at run-time.
EventScript_TestRunner_Dynamic2::
	goto 0 @ NOTE: '0' overwritten at run-time.

	.previous
