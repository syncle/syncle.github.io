import json
from util import dump_str_to_html_placeholder

def dump_member_info(i, name):
	if i['type'] == 'ms':
		course = 'class="student-hl-ms"'
	elif i['type'] == 'phd':
		course = 'class="student-hl-phd"'
	elif i['type'] == 'postdoc':
		course = 'class="student-hl-postdoc"'
	elif i['type'] == 'visiting':
		course = 'class="student-hl-visiting"'
	elif i['type'] == 'researcher':
		course = 'class="student-hl-researcher"'
	else:
		course = ''
	temp = '%s' % ('			<h5><a href="%s" target="_blank" %s>%s</a></h5>\n' % (i['web'], course, name) if 'web' in i else '			<h5><span %s>%s</span></h5>\n' % (course, name)) + \
				'%s' % ('			' + i['ms_start'] if 'ms_start' in i else '') + \
				'%s' % (' - ' + i['ms_end'] + '<br>\n' if 'ms_end' in i else '') + \
				'%s' % ('			' + i['ms_comment'] + '<br>\n' if 'ms_comment' in i else '') + \
				'%s' % ('			' + i['phd_start'] if 'phd_start' in i else '') + \
				'%s' % (' - ' + i['phd_end'] + '<br>\n' if 'phd_end' in i else '') + \
				'%s' % ('			' + i['phd_comment'] + '<br>\n' if 'phd_comment' in i else '') + \
				'%s' % ('			' + i['int_start'] if 'int_start' in i else '') + \
				'%s' % (' - ' + i['int_end'] + '<br>\n' if 'int_end' in i else '') + \
				'%s' % ('			' + i['int_comment'] + '<br>\n' if 'int_comment' in i else '') + \
				'%s' % ('			' + i['visit_start'] if 'visit_start' in i else '') + \
				'%s' % (' - ' + i['visit_end'] + '<br>\n' if 'visit_end' in i else '') + \
				'%s' % ('			' + i['visit_comment'] + '<br>\n' if 'visit_comment' in i else '') + \
				'%s' % ('			' + i['job'] + '<br>\n' if 'job' in i else '') + \
				'		</div>\n'
	return temp

def dump_hardware_info(i, name):
	temp = '%s' % ('			<h5><a href="%s" target="_blank">%s</a></h5>\n' % (i['web'], name) if 'web' in i else '			<h5>%s</h5>\n' % name) + \
				'%s' % ('			' + i['comment'] + '<br>\n' if 'comment' in i else '') + \
				'		</div>\n'
	return temp

def write_members(input_path, output_path, data, type, autogen):
	dump_str = []
	web = []
	data_enumerate = list(enumerate(data))
	for idx, name in data_enumerate:
		i = data[name]
		if ('type' in i and i['type'] == type):
			dump_str.append('		<div class="col-md-2 text-center">\n' + 
							'			<img src="%s" class="rounded-circle img-thumbnail shadow mb-2 d-none d-md-block">\n' % i['photo'])
			dump_str.append(dump_member_info(i, name))
	dump_str_to_html_placeholder(input_path, output_path, autogen, dump_str)

def write_students(input_path, output_path, data, autogen):
	dump_str = []
	web = []
	data_enumerate = reversed(list(enumerate(data)))
	for idx, name in data_enumerate:
		i = data[name]
		if ('type' in i and i['type'] == 'ms'):
			dump_str.append('		<div class="col-md-2 text-center">\n' + 
							'			<img src="%s" class="rounded-circle img-thumbnail shadow mb-2 d-none d-md-block">\n' % i['photo'])
			dump_str.append(dump_member_info(i, name))
		if ('type' in i and i['type'] == 'phd'):
			dump_str.append('		<div class="col-md-2 text-center">\n' + 
							'			<img src="%s" class="rounded-circle img-thumbnail shadow mb-2 d-none d-md-block">\n' % i['photo'])
			dump_str.append(dump_member_info(i, name))
	dump_str_to_html_placeholder(input_path, output_path, autogen, dump_str)

def write_hardware(input_path, output_path, data):
	dump_str = []
	web = []
	for idx, name in list(enumerate(data)):
		i = data[name]
		if ('available_now' in i and i['available_now'] == 'yes'):
			dump_str.append('		<div class="col-md-2 text-center">\n' + 
							'			<img src="%s" class="rounded-circle img-thumbnail shadow mb-2 d-none d-md-block">\n' % i['photo'])
			dump_str.append(dump_hardware_info(i, name))
	dump_str_to_html_placeholder(input_path, output_path, 'AUTOGEN::Hardware', dump_str)

if __name__ == "__main__":
	with open('../data/members.json') as f:
		data_members = json.load(f)
	with open('../data/hardware.json') as f:
		data_hardware = json.load(f)
	
	write_members('../source/html/lab_skeleton.html', '../source/html/lab.html', data_members, 'admin', 'AUTOGEN::Admin')
	write_members('../source/html/lab.html', '../source/html/lab.html', data_members, 'postdoc', 'AUTOGEN::PostDoc')
	write_students('../source/html/lab.html', '../source/html/lab.html', data_members, 'AUTOGEN::Students')
	write_members('../source/html/lab.html', '../source/html/lab.html', data_members, 'visiting', 'AUTOGEN::VisitingMembers')
	write_hardware('../source/html/lab.html', '../source/html/lab.html', data_hardware)
	write_members('../source/html/lab.html', '../source/html/lab.html', data_members, 'past', 'AUTOGEN::PastMembers')