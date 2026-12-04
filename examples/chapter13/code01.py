from financial_platform.chapter13 import gordon_growth, multistage_ddm
print('Gordon:', gordon_growth(5, .12, .05))
print('Two-stage DDM:', multistage_ddm([2, 3], .10, .04))
