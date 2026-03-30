var p_region_code = "";
var p_region_grade = "";
var p_region_name = "";
var p_dept_code = "";
var p_dept_name = "";
var taskType = "";
var userInfo
var codeNameObj = {
	"420222040400": {
		NAME: "𣲗山村村民委员会",
		REGION_NAME: "𣲗山村委会",
		SHORT_NAME: "𣲗山村委会",
	},
	"420222040000": {
		NAME: "𣲗源口镇人民政府",
		REGION_NAME: "𣲗源口镇",
		SHORT_NAME: "𣲗源口镇",
	},
	"420222042100": {
		NAME: "𣲗源口村村民委员会",
		REGION_NAME: "𣲗源口村委会",
		SHORT_NAME: "𣲗源口村委会",
	}
}
//部门首页不在一级栏目  不高亮
sessionStorage.setItem("active_nav_item", "");

// 部门首页如果带有参数 department，则将部门及区划定位到 department 指定的区划
var paramDepartment = getRequest()["department"];
// console.log(sessionStorage.getItem("p_dept_code"));
if (paramDepartment && paramDepartment != sessionStorage.getItem("p_dept_code")) {
	$.ajax({
		//url: "/web/bszn/dept/findDept.jspc",
		url: "/web/bszn/dept/getDeptInfo.jspc",
		type: "POST",
		async: false,
		data: { code: paramDepartment },
		dataType: "json",
		success: function (data) {
			// console.log(data);
			// console.log(paramDepartment);
			if (data.code === 1 && data.data.length > 0) {
				window.p_dept_code = data.data[0].CODE;
				window.p_dept_name = data.data[0].NAME;
				window.p_dept_shortName = data.data[0].SHORT_NAME;
				window.p_region_code = data.data[0].REGION_CODE;
				window.p_region_name = data.data[0].REGION_NAME;
				window.p_region_grade = data.data[0].REGION_GRADE;
				if (codeNameObj[data.data[0].REGION_CODE]) {
					window.p_dept_name = codeNameObj[data.data[0].REGION_CODE].NAME
					window.p_dept_shortName = codeNameObj[data.data[0].REGION_CODE].SHORT_NAME
					window.p_region_name = codeNameObj[data.data[0].REGION_CODE].REGION_NAME
				}

				sessionStorage.setItem("p_dept_code", window.p_dept_code);
				sessionStorage.setItem("p_dept_name", window.p_dept_name);
				sessionStorage.setItem("p_dept_shortName", window.p_dept_shortName);
				sessionStorage.setItem("p_region_code", window.p_region_code);
				sessionStorage.setItem("p_region_name", window.p_region_name);
				sessionStorage.setItem("p_region_grade", window.p_region_grade);
				// window.location.reload();
			} else {
				// console.log("初始化部门失败!");
			}
		},
		error: function (e) {
			// console.log("初始化部门失败!" + e);
		}
	})
}


$(document).ready(function () {
	//initRegionByDept();//初始化url中带的部门参数
	p_region_code = getSessionStorageData("p_region_code");
	p_region_grade = getSessionStorageData("p_region_grade");
	p_region_name = getSessionStorageData("p_region_name");
	p_dept_code = getSessionStorageData("p_dept_code");
	p_dept_name = getSessionStorageData("p_dept_name", '');

	setTaskTypeClickFunc();
	getItemList();
	// getTaskList();
	loadItemList();
	getItemType();
	$("#curdept").text("  " + p_dept_name);

	// 防止index.js后加载，通过定时器注册监听区划选择
	var listenRegionChange = setInterval(function () {
		if ($("#curName_h").length > 0) {
			$("#curName_h").on("change", function () {
				onHeadRegionChange();
			});
			clearInterval(listenRegionChange);
		}
	}, 10);
	// console.log("p_region_code", p_region_code);
	// 鄂州部门展示二维码
	if (p_region_code.indexOf("4207") != -1) {
		createQrcode();
	} else {
		$(".qrCode_content").hide();
	}



});

var onHeadRegionChange = function () {
	// 在部门首页通过顶部选择区划时，当前选择区划会被置空。此时跳转到首页
	window.location.href = "/index.html";
};

function taskClickFunc(obj) {
	$(obj).next('.zixiangtab').toggle();
	$(obj).find("span").toggleClass("qdsanjiao2");
	$(obj).parents(".qdul_li").toggleClass("bgcolor");

	var taskCode = $(obj).attr('data-id');
	initAction(taskCode);
	//initItem(taskCode);

}
function setTaskTypeClickFunc() {
	$('.t2_qdfl_p a').click(function () {
		$(".t2_qdfl_p a").removeClass('active');
		$(this).addClass('active');
		var taskType = $(this).attr('data-code');
		getTaskList(taskType);
	});
}
//获取事项列表
function getItemList() {
	var pageSize = getPageSize('itemListPage');
	var currentPage = getCurrentPage('itemListPage');
	var isOnline = $("#isOnline:checked").val();
	if (isOnline == "1") {
		isOnline = '1';
	} else {
		isOnline = '';
	}
	var type = "01,05,08,07,09,10,20";
	var pageForItemSearch = {
		"orgCode": p_dept_code, //部门编码
		"taskType": type,//事项类型
		"regionCode": p_region_code, //区划     区划查找有问题
		"areaGrade": p_region_grade, //区划等级
		"currentPage": currentPage, //当前页
		"pageSize": pageSize, //页面大小 
		"onlyLocalLevel": "1", //只显示本级
		"onlyGrfRSearch": "0", //是否是个人/法人查询（0否，1是）	
		"isOnline": isOnline
	};
	$.ajax({
		url: "/web/bszn/item_project_transaction",
		type: "POST",
		dataType: "json",
		//timeout: 2000,
		//contentType:'application/json;charset=utf-8',
		data: pageForItemSearch,
		success: function (data) {
			// console.log('部门事项......', data);
			if (data.code == "1") {

				var YWarr = data.data.records;
				var transactCodes = [];
				var html = "";
				var ahtml = "";
				if (YWarr != null && YWarr.length != 0) {
					for (var i = 0; i < YWarr.length; i++) {
						var taskType = YWarr[i].TASKTYPE;//事项类型
						var SXname = YWarr[i].TASKNAME; //事项名称
						var SXcode = YWarr[i].TASKCODE; //事项名称
						var taskName = YWarr[i].TASKNAME; //实施清单名称
						var BLXname = YWarr[i].TRANSACTNAME; //业务办理项名称
						// if (p_region_grade == '2') {  // 省级	
						// 	var BLXcode = YWarr[i].transactCode; //业务办理项编码
						// } else { // f级
						// 	if (taskType == '02' || taskType == '03' || taskType == '04' || taskType == '06') {  // 市级依职权
						// 		var BLXcode = YWarr[i].id;
						// 	} else {  // 市级其他
						// 		var BLXcode = YWarr[i].transactCode; //业务办理项编码
						// 	}
						// }
						var BLXcode = YWarr[i].TRANSACTCODE; //业务办理项编码

						var isOnline = YWarr[i].ISONLINE;//在线办理
						var regionName = YWarr[i].REGION_NAME;//区划名称
						var orgCode = YWarr[i].ORG_CODE;//部门编码
						if (BLXname == "" || BLXname == undefined) {
							BLXname = "事项名为空"
						}
						if (SXname == "" || SXname == undefined) {
							SXname = "事项名为空"
						}

						html += '<tr >';
						html += '<td class="clichr" style="cursor:pointer;" onclick="bszn(\'' + BLXcode + '\', \'' + taskType + '\', \'' + taskName + '\', \'' + SXcode + '\')">' + SXname + '</td>';
						html += '<td class="clichr" style="cursor:pointer;" onclick="bszn(\'' + BLXcode + '\', \'' + taskType + '\', \'' + taskName + '\', \'' + SXcode + '\')">' + BLXname + '</td>';
						// html += '<td>'+regionName+'</td>';
						html += '<td>';
						html += '<p class="qdbtn">';
						html += '<a href="javascript:;" onclick="consult(\'' + BLXcode + '\',\'' + orgCode + '\')">咨询</a> |';
						html += '<a name="' + BLXcode + '_item_collect" id="collect_' + BLXcode + '" href="javascript:;" onclick="collect(\'' + SXcode + '\',\'' + BLXcode + '\',\'' + BLXname + '\',this)" >收藏</a>';
						transactCodes.push(BLXcode);
						// html += '<a name="'+BLXcode+'_item_collect" href="javascript:;" onclick="cancelCollect(\''+BLXcode+'\',this)" style="display:none;">取消收藏</a>';
						html += '|';
						// html += '<a href="javascript:;">办事评价</a>|';
						if (isOnline == "1") {
							html += '<a href="javascript:;" onclick="wssb(\'' + BLXcode + '\')">在线办理</a>';
						} else {
							html += '<a href="javascript:;" class="noclick" >在线办理</a>';
						}
						html += '</p>';
						html += '</td>';
						html += '</tr>';
						// if(SXcode=="11420000MB1644959R2000115016003"||SXcode=="11420000MB1644959R2000115017005"){
						// 	getItemListpop(SXcode);
						// 	// $('.zgc_x').show();
						// 	// return;
						// }
					}
					$("#itemList").html(html);
					var pagehtml = commonPage(data.data.current, data.data.size, data.data.total, data.data.pages, getItemList, 'itemListPage');
					$("#itemListPage").html(pagehtml);

					updateItemFavoritesStatus(transactCodes);
				} else {
					loadEmptyPage("#itemList", "#itemListPage");
					console.log("部门事项检索出错 response.data=" + JSON.stringify(data));
				}
			} else {
				loadEmptyPage("#itemList", "#itemListPage");
				console.log("部门事项检索出错 response.data=" + JSON.stringify(data));
			}
		},
		error: function (e) {
			$("#itemList").html('<tr style="cursor:pointer;"><td colspan="4" style="text-align:center;">未查询到部门事项</td></tr>');
			$("#itemListPage").html("");
			console.log("部门事项检索出错了!");
			console.log(e);
		}
	})
}

function updateItemFavoritesStatus(transactCodes) {
	if (!userInfo) {
		userInfo = getCurrentOnlineUserInfo();
	}
	if (!userInfo.uias_userid) {
		// 如果未登录，则不加载收藏信息
		return;
	}

	$.ajax({
		url: '/web/user/member/userFavorites/selFavorites.jspc',
		data: { 'transactcode': transactCodes.join(",") },
		type: 'post',
		crossDomain: true,
		dataType: 'json',
		success: function (result) {
			if (result.code === 1) {
				for (var i = 0; i < result.data.length; i++) {
					$("#collect_" + result.data[i]).addClass("disabled").text("已收藏").attr("onclick", "").addClass("lable-bg-img4-ok");
				}
			}
		}
	});
}

//获取权责清单列表
function getTaskList(taskType) {
	var pageSize = getPageSize('taskListPage');
	var currentPage = getCurrentPage('taskListPage');
	var ZXWB = "1";
	var pageForItemSearch = {
		"orgCode": p_dept_code, //部门编码
		"isOnline": ZXWB, //是否网办
		"taskType": taskType, //事项类型
		"regionCode": p_region_code, //区划     区划查找有问题
		"areaGrade": p_region_grade, //区划等级
		"currentPage": currentPage, //当前页
		"pageSize": pageSize, //页面大小 
		"onlyLocalLevel": "1", //仅查本级
		"onlyGrfRSearch": "0" //是否是个人/法人查询（0否，1是）	
	};
	$.ajax({
		url: "/web/search/item/item_project",
		type: "POST",
		dataType: "json",
		//contentType:'application/json;charset=utf-8',
		data: pageForItemSearch,
		success: function (data) {
			if (data.code == "1") {
				var YWarr = data.data.result;
				var html = "";
				var ahtml = "";
				if (YWarr != null && YWarr.length != 0) {
					var temp = ''
					for (var i = 0; i < YWarr.length; i++) {
						var taskName = YWarr[i].taskName; //事项名称
						var taskCode = YWarr[i].taskCode; //事项编码
						var regionCode = YWarr[i].regionCode;
						var regionName = YWarr[i].regionName;
						if (taskName == "" || taskName == undefined) {
							taskName = "事项名为空"
						}
						if (taskCode != null && taskCode != '') {
							html += '<li class="qdul_li">';
							html += '<h1 class="qdtitle" data-id="' + taskCode + '" onclick="taskClickFunc(this)">';
							html += '<span class="qdsanjiao">&nbsp;</span>';
							html += '<small class="qdarea">' + regionName + '</small>';
							html += '<p class="qdbtil">' + taskName + '</p>';
							html += '</h1>';
							html += '<div class="zixiangtab">';
							html += '<div class="common_tab1">';
							html += '<ul class="tab_ul1" data-load="0" id="' + taskCode + '_act">';
							html += '</ul>';
							html += '</div>';
							html += '<div class="common_content_tab zong_tagContent" style="background-color: #fff" id="' + taskCode + '_item"></div>';
							html += '</div>';
							html += '</li>';
						}
					}
					$("#taskList").html(html);
					var pagehtml = commonPage(data.data.currentPage, data.data.pageSize, data.data.totalSize, data.data.totalPage, getTaskList, 'taskListPage');
					$("#taskListPage").html(pagehtml);
				} else {
					$("#taskList").html('<li class="qdul_li" style="text-align:center;line-height:5;">未查询到权责清单</li>');
					$("#taskListPage").html("");
					console.log("权责清单检索出错 response.data=" + JSON.stringify(data));
				}

			} else {
				$("#taskList").html('<li class="qdul_li" style="text-align:center;line-height:5;">未查询到权责清单</li>');
				$("#taskListPage").html("");
				console.log("权责清单检索出错 response.data=" + JSON.stringify(data));
			}

		},
		error: function (e) {
			$("#taskList").html('<li class="qdul_li" style="text-align:center;line-height:5;">未查询到权责清单</li>');
			$("#taskListPage").html("");
			console.log("权责清单检索出错了!");
			console.log(e);
		}
	})
}
//获取权责清单情形
function initAction(taskCode) {
	var dataLoad = $("#" + taskCode + "_act").attr('data-load');
	if (dataLoad == '1') {
		return;
	}
	$.ajax({
		url: '/web/tysl/ykypt/standard/transact/project/getActionByTaskCode',
		data: { "taskCode": taskCode },
		type: 'post',
		crossDomain: true,
		//async:false,
		dataType: 'json',
		success: function (data) {
			console.log(data);
			if (data.code == '1') {
				var actHtml = '';
				var taskAction = JSON.parse(data.data);
				for (var i in taskAction) {
					var act = taskAction[i];
					var actionCode = act.actionCode;
					var actionName = act.name;
					//actHtml += '<div class="btn" data-code="'+actionCode+'">'+actionName+'</div>';
					if (i == 0) {
						actHtml += '<li id="' + taskCode + '_' + actionCode + '_act" class="selectTag" ><a onclick="selectTag(\'' + i + '\',this);">' + actionName + '</a></li>';
						initItem(taskCode, actionCode, true);
					} else {
						actHtml += '<li id="' + taskCode + '_' + actionCode + '_act" ><a onclick="selectTag(\'' + i + '\',this);">' + actionName + '</a></li>';
						initItem(taskCode, actionCode, false);
					}
				}
				$("#" + taskCode + "_act").html(actHtml);
				$("#" + taskCode + "_act").attr('data-load', '1');
			}
		},
		error: function (e) {
			console.log(e);
		}
	});
}


function initItem(taskCode, actionCode, selectTag) {
	if (taskCode != null && taskCode != '' || actionCode != null && actionCode != '') {
		/*var dataLoad = $("#"+actionCode+"_item").attr('data-load');
		if(dataLoad == '1'){
			return;
		}*/
		var param = {
			"page": 1,
			"limit": 5,
			"taskCode": taskCode,
			"actionCode": actionCode
		};
		$.ajax({
			url: '/web/tysl/ykypt/standard/item/transact/selectPageList',
			data: param,
			type: 'post',
			crossDomain: true,
			dataType: "json",
			success: function (response) {//debugger;
				//console.log(response);
				if (response.code == 1) {
					var itemHtml = "";
					var data = JSON.parse(response.data);
					var currentPage = data.page;
					var pageSize = data.limit;
					var totalPage = data.pages;
					var totalSize = data.count;
					var itemList = data.data;
					if (!!itemList && itemList.length > 0) {
						if (selectTag) {
							itemHtml += '<div class="tagContent selectTag" data-load="1" id="' + taskCode + '_' + actionCode + '_item">';
						} else {
							itemHtml += '<div class="tagContent" data-load="1" id="' + taskCode + '_' + actionCode + '_item">';
						}
						itemHtml += '<table class="t2_gnlist">';
						itemHtml += '<tbody>';
						var hasItemFlag = false;
						for (var i in itemList) {
							var item = itemList[i];
							var orgCode = item.DeptCode;
							var transactCode = item.TransactCode;
							var transactName = item.TransactName;
							if (orgCode == p_dept_code) {
								hasItemFlag = true;

								itemHtml += '<tr>';
								itemHtml += '<td class="gntitle" onclick="toBsznPage(\'' + transactCode + '\')"><a href="javascript:;">• ' + transactName + '</a></td>';
								itemHtml += '<td class="gnbtnw">';
								itemHtml += '<p class="t2_gnbtn">';
								itemHtml += '<a href="javascript:;" onclick="consult(\'' + transactCode + '\')">咨询</a> | ';
								itemHtml += '<a name="' + transactCode + '_task_collect" href="javascript:;" onclick="collect(\'' + taskCode + '\',\'' + transactCode + '\',\'' + transactName + '\',this)">收藏</a>';
								itemHtml += '<a name="' + transactCode + '_task_collect" style="display:none;" href="javascript:;" onclick="cancelCollect(\'' + transactCode + '\',this)">取消收藏</a> ';
								itemHtml += '| ';
								itemHtml += '<a href="javascript:;" onclick="wssb(\'' + transactCode + '\')">在线办理</a>';
								itemHtml += '</p>';
								itemHtml += '</td>';
								itemHtml += '</tr>';
							}
						}
						itemHtml += '</tbody>';
						itemHtml += '</table>';
						if (hasItemFlag) {
							itemHtml += '<div class="paging">';
							itemHtml += '<div id="' + taskCode + '_' + actionCode + '_page" class="pagehtml">';
							var pra = { "p0": taskCode, "p1": actionCode };
							var h = commonPage(currentPage, pageSize, totalSize, totalPage, pageItem, taskCode + "_" + actionCode + "_page", pra);
							itemHtml += h;
							itemHtml += '</div>';
							itemHtml += '</div>';
							itemHtml += '</div>';
							$("#" + taskCode + "_item").append(itemHtml);
						} else {
							$("#" + taskCode + "_" + actionCode + "_act").html("");
						}
					}
					//$("#"+taskCode+"_item").attr('data-load','1');
				}
			}
		});
	} else {
		var html = '';
		html += '<div class="tagContent selectTag">';
		html += '</div>';
	}
}



function pageItem(params) {
	var taskCode = params.p0;
	var actionCode = params.p1;
	if (taskCode != null && taskCode != '' || actionCode != null && actionCode != '') {
		/*var dataLoad = $("#"+actionCode+"_item").attr('data-load');
		if(dataLoad == '1'){
			return;
		}*/
		var pageItemId = taskCode + "_" + actionCode + "_page";
		var pageSize = getPageSize(pageItemId);
		var currentPage = getCurrentPage(pageItemId);
		var param = {
			"page": currentPage,
			"limit": pageSize,
			"taskCode": taskCode,
			"actionCode": actionCode
		};
		$.ajax({
			url: '/web/tysl/ykypt/standard/item/transact/selectPageList',
			data: param,
			type: 'post',
			crossDomain: true,
			dataType: "json",
			success: function (response) {
				//console.log(response);
				if (response.code == 1) {
					var itemHtml = "";
					var data = JSON.parse(response.data);
					var currentPage = data.page;
					var pageSize = data.limit;
					var totalPage = data.pages;
					var totalSize = data.count;
					var itemList = data.data;
					if (!!itemList && itemList.length > 0) {
						itemHtml += '<table class="t2_gnlist">';
						itemHtml += '<tbody>';
						for (var i in itemList) {
							var item = itemList[i];
							var orgCode = item.DeptCode;
							var transactCode = item.TransactCode;
							var transactName = item.TransactName;
							if (orgCode == p_dept_code) {

								itemHtml += '<tr>';
								itemHtml += '<td class="gntitle" onclick="toBsznPage(\'' + transactCode + '\')"><a href="javascript:;">• ' + transactName + '</a></td>';
								itemHtml += '<td class="gnbtnw">';
								itemHtml += '<p class="t2_gnbtn">';
								itemHtml += '<a href="javascript:;" onclick="consult(\'' + transactCode + '\')">咨询</a> | ';
								itemHtml += '<a name="' + transactCode + '_task_collect" href="javascript:;" onclick="collect(\'' + taskCode + '\',\'' + transactCode + '\',\'' + transactName + '\',this)">收藏</a>';
								itemHtml += '<a name="' + transactCode + '_task_collect" style="display:none;" href="javascript:;" onclick="cancelCollect(\'' + transactCode + '\',this)">取消收藏</a> ';
								itemHtml += '| ';
								itemHtml += '<a href="javascript:;" onclick="wssb(\'' + transactCode + '\')">在线办理</a>';
								itemHtml += '</p>';
								itemHtml += '</td>';
								itemHtml += '</tr>';

							}
						}
						itemHtml += '</tbody>';
						itemHtml += '</table>';
						itemHtml += '<div class="paging">';
						itemHtml += '<div id="' + taskCode + '_' + actionCode + '_page" class="pagehtml">';
						var pra = { "p0": taskCode, "p1": actionCode };
						itemHtml += commonPage(currentPage, pageSize, totalSize, totalPage, pageItem, taskCode + "_" + actionCode + "_page", pra);
						itemHtml += '</div>';
						itemHtml += '</div>';
					}
					$("#" + taskCode + "_" + actionCode + "_item").html(itemHtml);
					//$("#"+taskCode+"_item").attr('data-load','1');
				}
			}
		});
	} else {
		var html = '';
		html += '<div class="tagContent selectTag">';
		html += '</div>';
	}
}

//获取事项类型
function getItemType() {
	$.ajax({
		type: "POST",
		url: "/web/bszn/find/infoProjectTypeItemCount.jspc",
		data: {
			"region_code": p_region_code,//区划编码
			"orgCode": p_dept_code//部门编码
		},
		dataType: "json",
		success: function (data) {
			if (data.code == "1") {
				var typeArr = data.data;
				var sqHtml = []; //依申请
				var zqHtml = []; //依职权
				var ggfwHtml = []; //公共服务
				var count = 0;
				for (var i = 0; i < typeArr.length; i++) {
					var typeObj = typeArr[i];

					var html = '<a href="javascript:;" onclick="typeSelectChange(this)" data-code="' + typeObj.TYPECODE + '"><span data-name>' + typeObj.TYPENAME + '</span><span data-count class="sub">' + typeObj.CT + '</span></a>';
					count += typeObj.CT / 1;

					var typeId = typeArr[i].TYPELETTER;//事项类型名称的英文简写
					if (typeId == 'XK' || typeId == 'JL' || typeId == 'JF' || typeId == 'CJ' || typeId == 'QR' || typeId == 'QT') {
						sqHtml.push(html);
					} else if (typeId == 'ZS' || typeId == 'JC' || typeId == 'CF' || typeId == 'QZ') {
						zqHtml.push(html);
					} else if (typeId == 'FW') {
						ggfwHtml.push(html);
					}
				}

				$("#sqList").html(sqHtml.join(""));
				$("#zqList").html(zqHtml.join(""));
				$("#ggfwList").html(ggfwHtml.join(""));
				$("#typeAllNum").text(count);
			}
		}
	})
}

function typeSelectChange(obj) {
	$("#typeAll").removeClass("active");

	taskType = $(obj).attr("data-code");
	var name = $(obj).find("span[data-name]").text();
	var count = $(obj).find("span[data-count]").text();
	var selectHtml = '<img src="../../images/righticon.png" alt=""/>  <a href="javascript:;" class="active">' + name + '<span>' + count + '</span><small onclick="removeSelect(this)">X</small></a>';
	$("#typeSelect").html(selectHtml);
	setCurrentPage('qzqdListPage', '1');
	loadItemList();

	$(".t2_qdfl_p").find("a").removeClass("active");
	$(obj).addClass("active");
}

function removeSelect(obj) {
	if (!$("#typeAll").hasClass("active")) {
		$("#typeAll").addClass("active");
	}
	$(obj).closest("span").empty();
	taskType = '';
	setCurrentPage('qzqdListPage', '1');
	loadItemList();
	$(".t2_qdfl_p").find("a").removeClass("active");
}
//权责清单事项列表
function loadItemList() {
	var deptCode = getSessionStorageData("p_dept_code");//部门code
	var pageForItemSearch = {
		"orgCode": deptCode, //部门编码
		"taskType": taskType,//事项类型
		"regionCode": p_region_code,//区划     区划查找有问题
		"areaGrade": p_region_grade,//区划等级
		"currentPage": getCurrentPage("qzqdListPage"),//当前页
		"pageSize": getPageSize("qzqdListPage")//页面大小
	};
	axiosAESRSAEncrypt({
		isparamsIn: true,
		isparamsOut: true,
		url: "/web/bszn/zwgk/qzqd/getQzqdItemList.jspc",
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		data: pageForItemSearch,
	}).then((res) => {
		
		res = JSON.parse(res);
		// console.log(res,'222');
		// 直接使用 res.pageList.records，没有 res.code 和 res.data 层级
		var YWarr = res.pageList.records;
		var transactCodes = [];
		var ahtml = "";
		if (YWarr != null && YWarr.length != 0) {
			for (var i in YWarr) {
				var item = YWarr[i];
				if (!item.taskName) {
					item.taskName = "事项名为空";
				}
				var sxNum = item.SXNUM;
				if (!item.SXNUM) {
					sxNum = 0;
				}
				let SHORT_NAME = item.SHORT_NAME;
				if (codeNameObj[item.REGION_CODE]) SHORT_NAME = codeNameObj[item.REGION_CODE].SHORT_NAME;
				ahtml += "<tr class='taskSelect' data-taskcode='" + item.TASKCODE + "' data-taskType='" + item.TASKTYPE + "'>" +
					"<td title='" + item.MULU + "'>" + item.MULU + "</td>" + //大项
					"<td title='" + item.TASKNAME + "'>" + item.TASKNAME + "（办理项：" + sxNum + "）</td>" + //子项
					"<td title='" + item.ORG_NAME + "'>" + SHORT_NAME + "</td>" + //部门
					"</tr>" +
					"<tr><td colspan='3'><ul class='xx_x clearfix'></ul></td></tr>";
			}

			$("#qzqdList").html(ahtml);

			var pagehtml = commonPage(res.pageList.current, res.pageList.size, res.pageList.total, res.pageList.pages, loadItemList, 'qzqdListPage');
			$("#qzqdListPage").html(pagehtml);
		} else {
			loadEmptyPage("#qzqdList", "#qzqdListPage");
		}
	}).catch(function (error) {
		loadEmptyPage("#qzqdList", "#qzqdListPage");
		// console.log("事项检索出错了!" + error);
	});
	// $.ajax({
	// 	url: "/web/bszn/zwgk/qzqd/getQzqdItemList.jspc",
	// 	type: "POST",
	// 	dataType: "json",
	// 	data: pageForItemSearch,
	// 	success: function (data) {
	// 		if (data.code == "1") {
	// 			var YWarr = data.data.pageList.records;
	// 			var transactCodes = [];
	// 			var ahtml = "";
	// 			if (YWarr != null && YWarr.length != 0) {
	// 				for (var i in YWarr) {
	// 					var item = YWarr[i];
	// 					// var itemName =  item.taskName;//事项名称
	// 					// var ywblxName = item.transactName;//业务办理项名称
	// 					if (!item.taskName) {
	// 						item.taskName = "事项名为空"
	// 					}
	// 					// if(!ywblxName){
	// 					// 	ywblxName = "事项名为空"
	// 					// }
	// 					var sxNum = item.SXNUM;
	// 					if (!item.SXNUM) {
	// 						sxNum = 0;
	// 					}
	// 					let SHORT_NAME = item.SHORT_NAME
	// 					if (codeNameObj[item.REGION_CODE]) SHORT_NAME = codeNameObj[item.REGION_CODE].SHORT_NAME
	// 					ahtml += "<tr class='taskSelect' data-taskcode='" + item.TASKCODE + "' data-taskType='" + item.TASKTYPE + "'>" +
	// 						"<td title='" + item.MULU + "'>" + item.MULU + "</td>" + //大项
	// 						"<td title='" + item.TASKNAME + "'>" + item.TASKNAME + "（办理项：" + sxNum + "）</td>" + //子项
	// 						"<td title='" + item.ORG_NAME + "'>" + SHORT_NAME + "</td>" + //部门
	// 						"</tr>" +
	// 						"<tr><td colspan='3'><ul class='xx_x clearfix'></ul></td></tr>"
	// 				}

	// 				$("#qzqdList").html(ahtml);

	// 				var pagehtml = commonPage(data.data.pageList.current, data.data.pageList.size, data.data.pageList.total, data.data.pageList.pages, loadItemList, 'qzqdListPage');
	// 				$("#qzqdListPage").html(pagehtml);
	// 			} else {
	// 				loadEmptyPage("#qzqdList", "#qzqdListPage");
	// 			}
	// 		} else {
	// 			console.log(data.msg);
	// 			loadEmptyPage("#qzqdList", "#qzqdListPage");
	// 		}
	// 	},
	// 	error: function (e) {
	// 		loadEmptyPage("#qzqdList", "#qzqdListPage");
	// 		console.log("事项检索出错了!" + e);
	// 	}
	// })
}
//获取业务办理项
$('.table_style2').on('click', '.taskSelect', function () {
	$(this).addClass('active_x').siblings().removeClass('active_x')
	$(this).next().addClass('active_x').toggle()
	$(this).siblings('.taskSelect').next().hide()
	var that = this;
	var taskCode = $(this).attr('data-taskcode')
	var taskType_x = $(this).attr('data-taskType')
	// console.log(taskType_x);

	var orgCode = getSessionStorageData("p_dept_code");//部门code;
	var taskType = '';
	var currentPage = 1;
	var currentPageSize = 10;
	if (!currentPage) {
		currentPage = 1;
	}
	if (!currentPageSize) {
		currentPageSize = 10;
	}
	var url = '/web/bszn/zwgk/qzqd/getQzqdSJYWList.jspc'
	/*var url = '/web/bszn/item_project_transaction'*/
	// console.log(url);
	var params = {
		"currentPage": "1",
		"pageSize": "100",
		"taskcode": taskCode,
	};
	$.ajax({
		url: url,
		data: params,
		type: 'post',
		crossDomain: true,
		dataType: 'json',
		success: function (res) {
			// console.log(res);

			if (res.code == 1 && res.data.records.length != 0) {
				var html_Li = '';
				var taskType = '';
				for (var i = 0; i < res.data.records.length; i++) {
					var element = res.data.records[i];
					taskType = element.TASKTYPE;
					switch (taskType) {
						case '01':
							taskType = '行政许可'
							break;
						case '02':
							taskType = '行政处罚'
							break;
						case '03':
							taskType = '行政强制'
							break;
						case '04':
							taskType = '行政征收'
							break;
						case '05':
							taskType = '行政给付'
							break;
						case '06':
							taskType = '行政检查'
							break;
						case '07':
							taskType = '行政确认'
							break;
						case '08':
							taskType = '行政奖励'
							break;
						case '09':
							taskType = '行政裁决'
							break;
						case '10':
							taskType = '其他行政权力'
							break;
						case '20':
							taskType = '公共服务'
							break;
						default:
							break;
					}
					switch (element.HANDLINGTIMES) {
						case '0':
							element.HANDLINGTIMES = '跑零次'
							break;
						case '1':
							element.HANDLINGTIMES = '跑一次'
							break;
						case '2':
							element.HANDLINGTIMES = '跑多次'
							break;
						default:
							break;
					}
					if (element.TASKTYPE == '02' || element.TASKTYPE == '03'
						|| element.TASKTYPE == '04' || element.TASKTYPE == '06') {
						element.HANDLINGTIMES = "";

					}
					if (element.HANDLINGTIMES == undefined) {
						element.HANDLINGTIMES = '';
					}
					var transactcode = element.TRANSACTCODE;
					if (element.ISONLINE == '1') {
						html_Li += '<li class="clearfix"><span class="itemZn" onclick="bszn(\'' + transactcode + '\', \'' + element.TASKTYPE + '\')" style="width:62%;padding:0 20px;cursor:pointer" title="' + element.TRANSACTNAME + '">' + element.TRANSACTNAME + '</span><span style="width:8%">' + taskType
							+ '</span> <span style="width:8%">' + element.HANDLINGTIMES + '</span> <a href="javascript:;" class="zixun_a" data-TRANSACTCODE="' + element.TRANSACTCODE + '" data-ORG_CODE="' + element.ORG_CODE + '" >咨询</a>' +
							'<a href="javascript:;" data-TRANSACTCODE="' + element.TRANSACTCODE + '" data-TASKCODE="' + element.TASKCODE + '" data-TRANSACTNAME="' + element.TRANSACTNAME + '" class="shoucang_a">收藏</a>' +
							'<a href="javascript:;" class="zxbl_a" data-TRANSACTCODE="' + element.TRANSACTCODE + '" >在线办理</a></li>'
					} else {
						html_Li += '<li class="clearfix"><span class="itemZn" onclick="bszn(\'' + transactcode + '\', \'' + element.TASKTYPE + '\')" style="width:62%;padding:0 20px;cursor:pointer">' + element.TRANSACTNAME + '</span><span style="width:8%">' + taskType + '</span> <span style="width:8%">' + element.HANDLINGTIMES + '</span> <a href="javascript:;" class="zixun_a" data-TRANSACTCODE="' + element.TRANSACTCODE + '" data-ORG_CODE="' + element.ORG_CODE + '" >咨询</a>' +
							'<a href="javascript:;" data-TRANSACTCODE="' + element.TRANSACTCODE + '" data-TASKCODE="' + element.TASKCODE + '" data-TRANSACTNAME="' + element.TRANSACTNAME + '" class="shoucang_a">收藏</a>' +
							'<a href="javascript:;" class="nozxbl_a" style="color: #D2D6DE;cursor: no-drop;" >在线办理</a></li>'
					}
				}
				$(that).next().find('.xx_x').html(html_Li)
			} else {
			}
		}
	})
})
function loadEmptyPage(contentSelector, pageSelector) {
	var tdNum = 4;
	if (contentSelector == "#qzqdList") {
		tdNum = 3;
	}
	var emptyContentHtml = "<tr><td colspan='" + tdNum + "'>" +
		"<p style='text-align: center;padding: 30px 0; color: #6A6A6B;line-height: 40px;'>" +
		"<img src='/images/zanwusc.png' alt=''><br>搜索结果为空</p>" +
		"</td></tr>";
	$(contentSelector).html(emptyContentHtml);
	$(pageSelector).html("");
}
//跳转在线咨询
function consult(transactCode, orgCode) {
	if (checkLogin(true, '/webview/bszn/zxts.html?transactCode=' + transactCode + '&orgCode=' + orgCode, true)) {
		window.open('/webview/bszn/zxts.html?transactCode=' + transactCode + '&orgCode=' + orgCode);
	}
}
//权责清单-----转到咨询
$('.tagContent').on('click', '.zixun_a', function () {
	var transactCode = $(this).attr('data-TRANSACTCODE')
	var orgCode = $(this).attr('data-ORG_CODE')
	consult(transactCode, orgCode)
})

function collect(taskCode, transactCode, transactName, obj) {
	toCollect(taskCode, transactCode, transactName, obj);
}

function cancelCollect(transactCode, obj) {
	toCancelCollect(transactCode, obj);
}
//收藏
$('body').on('click', '.shoucang_a', function () {
	var transactCode = $(this).attr('data-TRANSACTCODE')
	var taskCode = $(this).attr('data-TASKCODE')
	var transactName = $(this).attr('data-TRANSACTNAME')
	changeFavorites(this, taskCode, transactCode, transactName)
})
function changeFavorites(obj, taskCode, transactCode, transactName) {
	if (checkLogin(true, null, true)) {
		// console.log(1);
		doChangeFavorites(obj, taskCode, transactCode, transactName);
	}
}
function doChangeFavorites(obj, taskCode, transactCode, transactName) {
	if (!$(obj).hasClass("favorites")) {
		// 收藏
		$.ajax({
			url: '/web/user/member/userFavorites/addFavorites.jspc',
			data: { 'taskcode': taskCode, 'transactcode': transactCode, 'transactname': transactName },
			type: 'post',
			crossDomain: true,
			dataType: 'json',
			success: function (data) {
				if (data.code === 1) {
					layer.msg("收藏成功", { icon: 6 });
					$(obj).addClass("disabled").text("已收藏").attr("onclick", "").addClass("lable-bg-img4-ok");
					$(obj).removeClass('shoucang_a')
				}
			},
			error: function (e) {
				// console.log("连接服务器出错!");
			}
		});
	}
}
//在线办理
$('.zong_tagContent').on('click', '.zxbl_a', function () {
	var transactCode = $(this).attr('data-TRANSACTCODE')
	wssb(transactCode)
})
function wssb(transactCode) {
	/*toWssbPage(transactCode);*/
	if (checkLogin(true, '/webview/apply/sbIndex.html?transactCode=' + transactCode, true)) {
		window.open('/webview/apply/sbIndex.html?transactCode=' + transactCode);
	}
}

function bszn(transactCode, taskType, taskName, taskCode) {
	// console.log("taskCode",taskCode);
	// 探矿权变更登记和采矿权变更登记
	if (taskCode == "11420000MB1644959R2000115016003" || taskCode == "11420000MB1644959R2000115017005") {
		// getItemListpop(taskName,taskCode);
		window.open('/webview/bszn/bmsyDepartment.html?department=' + p_dept_name + '&taskName=' + taskName + '&taskCode=' + taskCode);
		// $('.zgc_x').show();
		return;
	}
	// newBsznPage(transactCode);
	//依职权
	if (taskType == "02" || taskType == "03" || taskType == "04" || taskType == "06") {
		if (sessionStorage.getItem("p_region_grade") == "3" || sessionStorage.getItem("p_region_grade") == "4") {
			window.open('/webview/bszn/bsznpage.html?transactCode=' + transactCode + '&taskType=' + taskType + '&type=szyzq');
		} else {
			window.open('/webview/bszn/bsznpage.html?transactCode=' + transactCode);
		};
	} else {
		window.open('/webview/bszn/bsznpage.html?transactCode=' + transactCode);
	};
	// window.open("/webview/bszn/bsznpage.html?transactCode=" + transactCode);
}

//通过url获取参数
//如  getRequest()["bsnum"];
function getRequest() {
	var url = location.search; //获取url中"?"符后的字串
	var theRequest = new Object();
	if (url.indexOf("?") != -1) {
		var str = url.substr(1);
		var strs = str.split("&");
		for (var i = 0; i < strs.length; i++) {
			theRequest[strs[i].split("=")[0]] = decodeURIComponent(strs[i].split("=")[1]);
		}
	}
	return theRequest;
}
// 鄂州部门展示二维码
function createQrcode() {
	// console.log("鄂州部门展示二维码", regionCode);
	$(".qrCode_text > canvas").remove();
	var text = window.location.href;
	$(".qrCode_text").qrcode({
		render: "canvas",
		width: 76,
		height: 76,
		text: text,
		background: "#ffffff",
		foreground: "black",
		src: "",
		// src: "/images/indexImg/logo-ico.png",
	});
}


//区划选取右上角关闭
$('body').on('click', '.close_model', function () {
	// 隐藏
	$('.zgc_x').hide();
})